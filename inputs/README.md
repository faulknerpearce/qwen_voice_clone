# Inputs

Text files and other content used as inputs for audio synthesis.

## Usage

Use these files with the audio generation script:

```bash
# Generate audio from a text file
python src/scripts/generate_audio.py inputs/text_to_synthesize.txt

# Or specify a different output filename
python src/scripts/generate_audio.py -o my_output.wav inputs/<text_file>.txt
```