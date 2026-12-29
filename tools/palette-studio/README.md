# Palette Studio TikTok clips

These are the scripts for the approved video format. Follow these steps for each clip.

1. Make a folder for the clip and put the coloring page in it as `art.jpg`.
2. Inside that folder, run `python3 ../rec.py "fx,fy;fx,fy;fx,fy" preview` to preview the taps. It writes `prev0.png` to `prev2.png`.
   - `fx,fy` are positions on the photo, as fractions of its width and height.
   - Each tap must land on a different color, not on an outline.
3. Run the same command without `preview` to record. Then run `python3 ../ramp.py` to speed-ramp the recording.
4. Run `python3 ../edit.py palette-studio-NAME.mp4 ["line one\nline two"]` to build the final clip in `videos/`. Pass `""` for a version with no text (silent).

## Order
The coloring page is shown first. Then the Match screen, the 3 taps, a scroll to the palette, and the Markers screen. The clip fades back to the coloring page so it loops.

## Banner
- Frosted-glass panel at 60% of the screen height, white lowercase text in the Fredoka font.
- The text types out letter by letter with soft keyboard sounds.
- The banner appears about 1 second before the first tap and is gone before the closing shot of the coloring page.
- The default hook is "this app finds ohuhu markers / in any image!".

## Requirements
- `pip install playwright pillow numpy`
- Chromium at `/opt/pw-browsers/chromium`
- The keyboard sounds come from the minimal-motion-quotes skill's `text_ticks.py`.
- Set the unlock code in the `PALETTE_CODE` environment variable. Never commit it (this repo is public).

## Screenshots for slideshows
Inside a clip folder, run `python3 ../shots.py "fx,fy;fx,fy;..."`. It saves plain 9:16 app screenshots (1170x2079) in `shots/`: one per tap, plus the match, palette, blends, markers and ideas screens.
