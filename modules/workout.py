# vim: foldmethod=expr foldtext=getline(v\:foldstart) foldexpr=indent(v\:lnum)\|\|indent(v\:lnum+1)\|\|getline(v\:lnum)[0]=='@'?1\:'<1' fillchars=fold\:\ 

# dependencies
import sys, os, inspect, tempfile, math, shutil, re
from dataclasses import dataclass

# configuration: all durations are in seconds
MAKE_MP3S = True if "WORKOUT_SKIP_MP3S" not in os.environ else False
CACHE_DIR = os.environ["HOME"] + "/.cache/workout"
DRILLS_DIR = "1.drills"
PHRASES_DIR = "2.phrases"
SECTIONS_DIR = "3.sections"
PIECES_DIR = "4.pieces"
BACKING_DIR = "5.tracks"
VIDEO_TYPE="mp4"
VIDEO_SIZE="176:144"
VIDEO_FPS="10"
VIDEO_CODEC="mpeg4"
AUDIO_CODEC="aac"
AUDIO_RATE="48000"
NUM_PADDING = 5
DRILL_LENGTH = 180
METRONOME_INSTRUMENT = 116 - 1 # woodblock
GUNSHOT_INSTRUMENT = 128 - 1   # gunshot
DRONE_INSTRUMENT = 57 - 1      # trumpet (closest to perfect pitch)
FADE_LENGTH = 2.5
DELAY = 10
REPS = 5
SLOW_MULT=0.66

# output preparation
TARGET_DIR = "target" if "WORKOUT_TARGET_DIR" not in os.environ else os.environ["WORKOUT_TARGET_DIR"]

# global state
drills = {}
phrases = {}

# data structures
@dataclass # Note
class Note:
  beat: str
  degree: str
  attack: str
  vol_start: str
  vol_stop: str
  sustain: str
  label: str

@dataclass # Phrase
class Phrase:
  start: float
  label: str
  notes: list[Note]
  stop: float
  skip: bool

@dataclass # Section
class Section:
  function: str
  label: str
  phrases: list[Phrase]

@dataclass # Piece
class Piece:
  instrument: str
  number: int
  name: str
  video_id: str
  meter: int
  tempo: int
  tonic: str
  sections: list[Section]
  speed: float
  video: bool
  perform: bool


# constructors
def lyrics(start, id, lyrics, template_id, stop=0):
  """ clone a phrase, but with different lyrics and different start and stops """
  template = phrases[template_id]
  split_lyrics = re.split("[- ]", lyrics)
  return phrase(start, id, list(map(lambda z: Note(
    beat = z[0].beat,
    degree = z[0].degree,
    attack = z[0].attack,
    vol_start = z[0].vol_start,
    vol_stop = z[0].vol_stop,
    sustain = z[0].sustain,
    label = z[1]), zip(template.notes, split_lyrics))), stop, False)

def notes(text: str) -> list[Note]:
  """
    parse a block of notes line by line and return an array of Notes
  """
  return list(map(parse_note, filter(lambda x: len(x) > 0, map(str.strip, text.split("\n")))))

def phrase(start, label, notes=[], stop=0, skip=False):
  "constructor for phrases, which keeps a reference to the phrases created"
  p = Phrase(start, label, notes, stop, skip)
  phrases[label] = p
  return p

def piece(number, name, video_id, meter, tempo, tonic, sections, speed=1.0, video=True, perform=True):
  "construct and process a piece in one step)"
  process_piece(Piece("workout", number, name, video_id, meter, tempo, tonic, sections, speed, video, perform), None, None, None, None)

def repeat(start, id, stop=0, skip=True):
  """
    Create a new phrase with the same notes as the phrase with the given id.
    New mp3 start and stop times can be provided if desired. This function
    does not clone the notes.
  """
  return Phrase(start, id, phrases[id].notes, stop, skip)

def section(function, label, phrases):
  return Section(function, label, phrases)


# functions
def add(note, interval):
  "add base-12 notes and intervals"
  return decimal_to_note(note_to_decimal(note) + note_to_decimal(interval))

def cut_audio_chunk(source, start, stop, outfile, speed=1.0):
  if MAKE_MP3S and not os.path.exists(outfile):
    to = stop + FADE_LENGTH
    fade_start = stop - start
    os.system(f"""
    ffmpeg -nostdin -loglevel error -ss {start} -to {to} -i {source} -ac 1 -ar {AUDIO_RATE} -q 4 \
           -af volume=replaygain=track:replaygain_noclip=0,afade=out:st={fade_start}:d={FADE_LENGTH},atempo={speed} \
           "{outfile}" """)

def cut_video_chunk(source, start, stop, outfile, speed=1.0):
  if MAKE_MP3S and not os.path.exists(outfile):
    to = stop + FADE_LENGTH
    fade_start = stop - start
    os.system(f"""
      ffmpeg -nostdin -loglevel error -ss {start} -to {to} -i {source} -ac 1 -ar {AUDIO_RATE} -q 4 \
             -af volume=replaygain=track:replaygain_noclip=0,afade=out:st={fade_start}:d={FADE_LENGTH},atempo={speed} \
             -vf scale="{VIDEO_SIZE}:force_original_aspect_ratio=decrease,pad={VIDEO_SIZE}:(ow-iw)/2:(oh-ih)/2,fade=out:st={fade_start}:d={FADE_LENGTH},setpts=PTS/{speed}" \
             -r {VIDEO_FPS} -vcodec {VIDEO_CODEC} -acodec {AUDIO_CODEC} "{outfile}" """)

def decimal_to_note(note):
  if not note:
    return "0"
  else:
    return decimal_to_note(note // 12).lstrip("0") + "0123456789XY"[note % 12]

def get_video(id):
  video_file = f"{CACHE_DIR}/{id}.mp4"
  if MAKE_MP3S and not os.path.exists(video_file):
    os.makedirs(CACHE_DIR, exist_ok=True)
    os.system(f"yt-dlp --js-runtimes node -f 'bestvideo[height<=480]+bestaudio' -t mp4 https://www.youtube.com/watch?v={id} -o '{video_file}'")
    os.system(f"loudgain --pregain=5 --clip --tagmode=i '{video_file}'")
  return video_file

def half(val):
  return int(val / 2)

def has_intro(piece):
  return len(piece.sections) > 0 and len(piece.sections[0].phrases) > 0 and piece.sections[0].phrases[0].skip == True

def is_skipped(section):
  for p in section.phrases:
    if p.skip == False: return False
  return True

def make_audio_bracket(piece, start, stop, outfile, clicks=True, speeds=[], album=""):
  with tempfile.TemporaryDirectory() as tmpdir:
    if MAKE_MP3S and not os.path.exists(outfile):
      source = get_video(piece.video_id)
      concat = f"{tmpdir}/concat.txt"
      with open(concat, "w") as f:

        # create chunks for each practise speed
        for speed in (speeds if speeds else [piece.speed]):
          intro = f"{tmpdir}/{speed}_intro.mp3"
          chunk = f"{tmpdir}/{speed}_chunk.mp3"
          make_audio_intro(piece.meter, piece.tempo * speed, intro, clicks)
          cut_audio_chunk(source, start, stop, chunk, speed)
          f.write(f"file {intro}\n")
          f.write(f"file {chunk}\n")

      # concatenate the chunks
      os.system(f"""ffmpeg -nostdin -loglevel error -f concat -safe 0 -i "{concat}" \
                           -acodec copy -metadata album="{album}" "{outfile}" """)
      print(f"wrote {outfile}")

def make_audio_intro(meter, tempo, outfile, clicks=True):
  if clicks:
    length = meter / tempo * 60 + DELAY
    make_mp3(f"""
      X:0
      M:1/4
      L:1/4
      K:C
      Q:60
      {"|z" * DELAY}
      %%MIDI program {METRONOME_INSTRUMENT}
      Q:{tempo}
      {"|c" * meter}
      """, outfile, length)
  else:
    make_silence(DELAY, outfile)

def make_brackets(piece, start, stop, outputdir, label):
  speeds = [SLOW_MULT * piece.speed, piece.speed]
  if piece.video == True:
    make_video_bracket(piece, start, stop, f"{outputdir}/{label}.{VIDEO_TYPE}", True, speeds)
  else:
    make_audio_bracket(piece, start, stop, f"{outputdir}/{label}.mp3", True, speeds)

def make_drill(instrument, params={}, reps=REPS):
  "make a drill card, ensuring it is unique, and formatting it appropriately as a text file"

  # format drill card
  name = inspect.stack()[1].function
  text = name + " x" + str(reps) + "\n"
  for key in params:
    if params[key]:
      text += key[0:3].upper() + " "
      if isinstance(params[key], list):
        text += " ".join(params[key]) + "\n"
      else:
        text += str(params[key]) + "\n"

  # add or increment the collection
  if instrument not in drills:
    drills[instrument] = {}
  if text in drills[instrument]:
    drills[instrument][text] += 1
    return False
  else:
    drills[instrument][text] = 1
    return True

def make_drone(instrument, note):
  """
    make a drone of a single pitch which lasts for DRILL_LENGTH seconds
    and finishes with an alarm
  """
  make_mp3(f"""
    X:0
    M:4/4
    L:1/4
    Q:4
    K:C transpose={note_to_decimal(note)}
    %%MIDI program {DRONE_INSTRUMENT}
    {"|C,,,," * int(4 * DRILL_LENGTH / 60)}
    %%MIDI program {GUNSHOT_INSTRUMENT}
    Q:60
    K:C
    |cccc|z4""", f"../../../{instrument}/{DRILL_DIR}/=P0{note}.mp3")

def make_flashcard(num, name, tempo, notes, to_string, reps=1):
  if len(notes) == 0: return

  # format drill card
  text = f"{name} @{tempo} x{reps}\n"
  for note in notes: text += to_string(note) + "\n"
  with open(str(num).zfill(NUM_PADDING) + ".txt", "w") as f: f.write(text)

def make_gunshot(outfile):
  make_mp3(f"""
    X:0
    M:4/4
    L:1/4
    Q:60
    K:C
    %%MIDI program {GUNSHOT_INSTRUMENT}
    cccc|z4|""", outfile)

def make_hash(name, params):
  """
    hash a drill with the given parameters, such that combinations
    resulting in the same physics result in the same value
  """
  keys = params.copy()
  if "lyrics" in keys: del keys["lyrics"]
  if "index" in keys: del keys["index"]
  if "rhythm" in keys: keys["rhythm"] = shift_rhythm(keys["rhythm"])
  return name + str(keys)

def make_metronome(instrument, tempo, outfile):
  """
    make a metronome for the given piece which goes for DRILL_LENGTH seconds
    before sounding an alarm
  """
  if MAKE_MP3S:
    countdown_notes = int(tempo/8) # fifteen seconds at half tempo
    metronome_notes = int(tempo * DRILL_LENGTH / 60)
    make_mp3(f"""
      X:0
      M:1/4
      L:1/4
      K:C
      %%MIDI program {METRONOME_INSTRUMENT}
      Q:{half(tempo)}
      {"|C" * countdown_notes}
      %%MIDI program {DRONE_INSTRUMENT}
      |c
      Q:{tempo}
      %%MIDI program {METRONOME_INSTRUMENT}
      {"|c" * metronome_notes}
      %%MIDI program {GUNSHOT_INSTRUMENT}
      Q:60
      {"|c" * 4}
      """, outfile)

def make_mp3(score, filename, length=0):
  "convert an abc score to an mp3 file"
  if MAKE_MP3S and not os.path.exists(filename):
    with tempfile.TemporaryDirectory() as tmpdir:
      to = "" if (length == 0) else f"-to {length}"
      os.system(f"""echo '{strip_multiline(score)}' | \
          abc2midi /dev/stdin -quiet -silent -o {tmpdir}/out.midi
          fluidsynth --quiet --fast-render {tmpdir}/out.wav --gain 5 --sample-rate {AUDIO_RATE} {tmpdir}/out.midi
          ffmpeg -loglevel error -i {tmpdir}/out.wav -ac 1 -ar {AUDIO_RATE} -q 4 {to} "{filename}"
          """)

def make_silence(seconds, filename):
  if MAKE_MP3S and not os.path.exists(filename):
    os.system(f"ffmpeg -nostdin -loglevel error -f lavfi -i anullsrc=r=48000:cl=mono -t {seconds} {filename}")

def make_video_bracket(piece, start, stop, outfile, clicks=True, speeds=[]):
  with tempfile.TemporaryDirectory() as tmpdir:
    if MAKE_MP3S and piece.video and not os.path.exists(outfile):
      source = get_video(piece.video_id)
      concat = f"{tmpdir}/concat.txt"
      with open(concat, "w") as f:

        # create chunks for each practise speed
        for speed in (speeds if speeds else [piece.speed]):
          intro = f"{tmpdir}/{speed}_intro.{VIDEO_TYPE}"
          chunk = f"{tmpdir}/{speed}_chunk.{VIDEO_TYPE}"
          cut_video_chunk(source, start, stop, chunk, speed)
          make_video_intro(piece.meter, piece.tempo * speed, chunk, intro, clicks)
          f.write(f"file {intro}\n")
          f.write(f"file {chunk}\n")

      # concatenate the chunks: re-encodes for buggy video players
      os.system(f"""ffmpeg -nostdin -loglevel error -f concat -safe 0 -i "{concat}" \
                           -r {VIDEO_FPS} -vcodec {VIDEO_CODEC} -acodec {AUDIO_CODEC} "{outfile}" """)
      print(f"wrote {outfile}")

def make_video_intro(meter, tempo, infile, outfile, clicks=True):
  video_frame = f"{outfile}.png"
  audio_intro = f"{outfile}.mp3"
  make_audio_intro(meter, tempo, audio_intro, clicks)
  os.system(f"""ffmpeg -nostdin -loglevel error -i "{infile}" -frames 1 "{video_frame}" """)
  os.system(f"""ffmpeg -nostdin -loglevel error -loop 1 -t {FADE_LENGTH} -i "{video_frame}" -i "{audio_intro}" \
                       -vf fade=in:st=0:d={FADE_LENGTH} \
                       -r {VIDEO_FPS} -vcodec {VIDEO_CODEC} -acodec {AUDIO_CODEC} "{outfile}" """)

def make_whole(mp3, speed=1, silence=0):
  if MAKE_MP3S:
    outfile = bracketnum() + "B.mp3"
    os.system(f"""
    ffmpeg -nostdin -loglevel error -i {mp3} -ac 1 -ar 48000 -q 4 \
           -af atempo={speed},adelay={silence}s:all=true "{outfile}"
           """)

def mcd(dirname):
  os.makedirs(dirname, exist_ok=True)
  os.chdir(dirname)

def normalise_tab(tab):
  "remove bar lines and spaces and replace repeat marks"
  raw = tab.replace(" ", "").replace("|", "").replace("\n", "")
  result = []
  for i, letter in enumerate(raw):
    result.append(letter if letter != "=" else result[i-1])
  return ''.join(result)

def note_to_decimal(note):
  return int(str(note).replace("X", "A").replace("Y", "B"), 12)

def parse_note(text: str):
  """
    field order: beat (space) degree (space) attack vol_start vol_stop sustain (space) label
    example:
     1 0 L44= twin-
     2 = ==== kle
     3 7 ==== twin-
     4 = ==== kle
  """
  return Note(text[0], text[2], text[4], text[5], text[6], text[7], text[9:])

def process_piece(piece, defaults_function, phrase_function, transition_function, note_function):
  """
  scan the score of each piece and generate drills by calling the given functions during the scan:
    defaults_function(note, next)
    phrase_function(piece, section, phrase)
    transition_function(tempo, first_note, second_note, next_note)
    note_function(tempo, note, next)

  if there is nothing to do at a given step, pass the function as None
  """
  # prepare the filesystem
  outputdir = f"{TARGET_DIR}/{piece.instrument}/"
  os.makedirs(f"{outputdir}/{DRILLS_DIR}", exist_ok=True)
  os.makedirs(f"{outputdir}/{PHRASES_DIR}", exist_ok=True)
  os.makedirs(f"{outputdir}/{SECTIONS_DIR}", exist_ok=True)
  os.makedirs(f"{outputdir}/{PIECES_DIR}", exist_ok=True)
  os.makedirs(f"{outputdir}/{BACKING_DIR}", exist_ok=True)

  # calculate defaults
  for s, section in enumerate(piece.sections):
    for p, phrase in enumerate(section.phrases):

      # infer missing stop timestamps
      if not phrase.stop:
        if p < len(section.phrases) - 1:
          phrase.stop = section.phrases[p + 1].start
        else:
          phrase.stop = piece.sections[s + 1].phrases[0].start

      # apply defaults to note fields
      if defaults_function != None:
        for n, note in enumerate(phrase.notes):
          if n < len(phrase.notes) - 1: defaults_function(note, phrase.notes[n + 1])

  # create piece practise bracket
  piece_num = str(piece.number).zfill(3)
  if len(piece.sections) > 1:
    start = piece.sections[0].phrases[0].start
    stop = piece.sections[-1].phrases[-1].stop
    make_brackets(piece, start, stop, outputdir, f"{PIECES_DIR}/00.{piece_num}.{piece.name}")

  # process sections
  for i in range(len(piece.sections)):
    section = piece.sections[i]
    if not is_skipped(section) and len(section.phrases) > 1:

      # create section practise bracket
      start = section.phrases[0].start
      stop = section.phrases[-1].stop
      section_num = str(i + 1).zfill(2)
      make_brackets(piece, start, stop, outputdir, f"{SECTIONS_DIR}/00.{piece_num}{section_num}.{section.label}")

      # process phrases
      for j in range(len(section.phrases)):
        phrase = section.phrases[j]
        if not phrase.skip:
          if phrase_function != None: phrase_function(piece, section, phrase)

          # process notes
          notes = phrase.notes
          for k in range(len(notes)):
            if k < len(notes) - 2 and transition_function != None: transition_function(piece.tempo, notes[k], notes[k+1], notes[k+2])
            if k < len(notes) - 1 and note_function != None: note_function(piece.tempo, notes[k], notes[k+1])

          # create phrase practise bracket
          phrase_num = str(j + 1).zfill(2)
          make_brackets(piece, phrase.start, phrase.stop, outputdir,
              f"{PHRASES_DIR}/00.{piece_num}{section_num}{phrase_num}.{phrase.label}")

  # make backing track
  if piece.perform:
    make_audio_bracket(piece,
        start = piece.sections[0].phrases[0].start,
        stop = piece.sections[-1].phrases[-1].stop,
        outfile = f"{outputdir}/{BACKING_DIR}/{piece_num}.{piece.name}.mp3",
        clicks = not has_intro(piece),
        speeds = [piece.speed],
        album = f"jam.{piece.instrument}")

def shift_rhythm(rhythm):
  "shift a rhythm pattern to start on the first beat"
  onsets = "1bar2dup3cet4mow"
  shift = int(onsets.index(rhythm[0]) / 4) * 4
  if shift == 0:
    return rhythm
  else:
    return "".join(map(lambda c: onsets[onsets.index(c) - shift], rhythm))

def strip_multiline(string):
  return '\n'.join(line.strip() for line in string.splitlines())

def write_drill_cards():
  for instrument, counted_drills in drills.items():
    sorted_drills = dict(sorted(counted_drills.items(), key=lambda x: x[1], reverse=True))
    num = 0
    for text in sorted_drills:
      with open(f"{TARGET_DIR}/{instrument}/{DRILL_DIR}/{str(num).zfill(NUM_PADDING)}.txt", "w") as f: f.write(text)
      num += 1


