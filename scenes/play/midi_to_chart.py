"""MIDI to chart converter for PyRhythm."""
from collections import defaultdict
from dataclasses import dataclass
import statistics

from mido import MidiFile, tempo2bpm


@dataclass
class NoteData:
    """Data class representing a note in the chart."""
    lane: int
    time: float
    type: str = "tap"
    y: int = 480

    def __repr__(self):
        return (
            f'NoteData(lane={self.lane}, '
            f'time={self.time}, type="{self.type}")'
        )


def midi_to_chart(midi_file_path: str) -> list[NoteData]:
    """Convert a MIDI file to a chart of notes."""
    midi = MidiFile(midi_file_path)

    bpm = get_bpm(midi)
    print(f"Detected BPM: {bpm}")

    notes_by_time = extract_notes_with_time(midi)

    chart_notes = map_to_lanes(notes_by_time)

    chart_notes = limit_simultaneous_notes(chart_notes, max_notes=3)

    chart_notes = prevent_lane_collisions(chart_notes, min_interval=0.1)

    chart_notes.sort(key=lambda x: x.time)

    return chart_notes


def get_bpm(midi: MidiFile) -> float:
    """Extract BPM from MIDI file."""
    tempos = []

    for track in midi.tracks:
        for msg in track:
            if msg.type == 'set_tempo':
                tempos.append(tempo2bpm(msg.tempo))

    if tempos:
        return statistics.median(tempos)
    return 120.0


def extract_notes_with_time(midi: MidiFile) -> dict[float, list[int]]:
    """Extract notes from MIDI file with their timestamps."""
    notes_by_time = defaultdict(list)

    tempo_map = []
    ticks_per_beat = midi.ticks_per_beat

    for track in midi.tracks:
        current_tick = 0
        for msg in track:
            current_tick += msg.time
            if msg.type == 'set_tempo':
                tempo_map.append((current_tick, msg.tempo))

    tempo_map.sort(key=lambda x: x[0])

    if not tempo_map or tempo_map[0][0] > 0:
        tempo_map.insert(0, (0, 500000))

    for track in midi.tracks:
        current_tick = 0

        for msg in track:
            current_tick += msg.time

            if msg.type == 'note_on' and msg.velocity > 0:
                time_seconds = ticks_to_seconds(
                    current_tick, tempo_map, ticks_per_beat
                )
                notes_by_time[time_seconds].append(msg.note)

    return notes_by_time


def ticks_to_seconds(tick: int, tempo_map: list, ticks_per_beat: int) -> float:
    """Convert MIDI ticks to seconds."""
    time_seconds = 0.0
    previous_tick = 0
    current_tempo = tempo_map[0][1]

    for tempo_tick, tempo in tempo_map:
        if tempo_tick > tick:
            break

        tick_diff = tempo_tick - previous_tick
        time_seconds += (
            (tick_diff / ticks_per_beat) * (current_tempo / 1_000_000)
        )

        previous_tick = tempo_tick
        current_tempo = tempo

    tick_diff = tick - previous_tick
    time_seconds += (tick_diff / ticks_per_beat) * (current_tempo / 1_000_000)

    return time_seconds


def map_to_lanes(notes_by_time: dict[float, list[int]]) -> list[NoteData]:
    """Map MIDI notes to 4 lanes based on pitch."""
    all_pitches = []
    for pitches in notes_by_time.values():
        all_pitches.extend(pitches)

    if not all_pitches:
        return []

    min_pitch = min(all_pitches)
    max_pitch = max(all_pitches)
    pitch_range = max_pitch - min_pitch

    chart_notes = []

    for time, pitches in notes_by_time.items():
        for pitch in pitches:
            if pitch_range > 0:
                normalized = (pitch - min_pitch) / pitch_range
                lane = min(int(normalized * 4), 3)
            else:
                lane = 1

            chart_notes.append(NoteData(lane=lane, time=time, type="tap"))

    return chart_notes


def limit_simultaneous_notes(
    notes: list[NoteData], max_notes: int = 3
) -> list[NoteData]:
    """Limit the number of simultaneous notes."""
    time_threshold = 0.02

    notes_by_time = defaultdict(list)
    for note_item in notes:
        rounded_time = (
            round(note_item.time / time_threshold) * time_threshold
        )
        notes_by_time[rounded_time].append(note_item)

    filtered_notes = []

    for _time, time_notes in notes_by_time.items():
        if len(time_notes) <= max_notes:
            filtered_notes.extend(time_notes)
        else:
            selected = select_diverse_notes(time_notes, max_notes)
            filtered_notes.extend(selected)

    return filtered_notes


def select_diverse_notes(
    notes: list[NoteData], max_notes: int
) -> list[NoteData]:
    """Select diverse notes across different lanes."""
    lanes = defaultdict(list)
    for note_item in notes:
        lanes[note_item.lane].append(note_item)

    selected = []

    for lane in sorted(lanes.keys()):
        if len(selected) < max_notes:
            selected.append(lanes[lane][0])

    return selected


def prevent_lane_collisions(
    notes: list[NoteData], min_interval: float = 0.1
) -> list[NoteData]:
    """Prevent notes in the same lane from being too close together."""
    notes.sort(key=lambda x: (x.lane, x.time))

    filtered = []
    last_time_by_lane = {}

    for note_item in notes:
        if note_item.lane not in last_time_by_lane:
            filtered.append(note_item)
            last_time_by_lane[note_item.lane] = note_item.time
        else:
            time_diff = note_item.time - last_time_by_lane[note_item.lane]
            if time_diff >= min_interval:
                filtered.append(note_item)
                last_time_by_lane[note_item.lane] = note_item.time

    return filtered


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        midi_path = sys.argv[1]
        chart = midi_to_chart(midi_path)

        print(f"\nGenerated chart: {len(chart)} notes")
        print("\nFirst 10 notes:")
        for note_result in chart[:10]:
            print(
                f"  Time: {note_result.time:.3f}s, "
                f"Lane: {note_result.lane}, Type: {note_result.type}"
            )
    else:
        print("Usage: python midi_to_chart.py <midi_file_path>")

