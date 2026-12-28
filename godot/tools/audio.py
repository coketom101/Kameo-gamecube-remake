"""Prepares the music and sound effects: python3 tools/audio.py <folder with the source tracks> <folder with the CC0 effects>
Music is cut to a loop (the tail is faded over the head so the join cannot be heard), levelled and encoded. Sources and licences
are listed in ASSET_SOURCES.md."""
import os
import subprocess
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio")
# name: source, first second, last second, fade
MUSIC = {
    "music_title": ("HeroesTheme.ogg", 0.0, 112.0, 3.0),
    "music_glade": ("Danza.ogg", 0.0, 83.0, 3.0),
    "music_quiet": ("MysticalTheme.ogg", 0.0, 88.0, 4.0),
    "music_battle": ("HeroicMinority.ogg", 42.0, 118.0, 2.0),
    "music_boss": ("BattleWinter.ogg", 14.0, 134.0, 2.5),
    "music_canyon": ("Steeps.ogg", 0.0, 100.0, 3.0),
    "music_ruins": ("RuinousLaments.ogg", 0.0, 100.0, 4.0),
    "music_village": ("LazyDay.ogg", 13.0, 136.0, 3.0),
    "music_deep": ("MysticalCaverns.ogg", 0.0, 90.0, 4.0),
}
SFX = {
    "quake": "cinematic-hits/cinematic-slam-big", "blast": "booms-and-bass/boom-hit-strong", "whirl": "whooshes/whoosh-slow-hard", "gather": "risers-and-fallers/riser-1s-soft", "ultra": "cinematic-hits/cinematic-drum-massive",
    "shimmer": "shimmers/shimmer-long-sparkle", "heal": "shimmers/shimmer-medium-soft", "levelup": "notifications/notification-success-flourish", "victory": "logo-stings/sting-bold-long", "summon": "appear-and-vanish/appear-burst",
    "swing": "swishes-and-zips/swish-hard", "swing2": "swishes-and-zips/swish-medium", "clang": "impacts/impact-heavy-hard", "thud": "impacts/impact-deep-hard", "crystal": "foley/foley-glass-touch", "beam": "risers-and-fallers/faller-1s-strong",
}


def run(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def main(music, sfx):
    for name, (src, a, b, x) in MUSIC.items():
        n = b - a
        f = (f"[0:a]atrim={a}:{b},asetpts=N/SR/TB,aresample=44100,asplit=3[p][q][r];"
             f"[p]atrim={n - x}:{n},asetpts=N/SR/TB,afade=t=out:d={x}:curve=qsin[tail];[q]atrim=0:{x},asetpts=N/SR/TB,afade=t=in:d={x}:curve=qsin[head];"
             f"[r]atrim={x}:{n - x},asetpts=N/SR/TB[mid];[tail][head]amix=2:normalize=0[join];[join][mid]concat=n=2:v=0:a=1,loudnorm=I=-17:TP=-1.5:LRA=11,aresample=44100")
        run("-i", os.path.join(music, src), "-filter_complex", f, "-c:a", "libvorbis", "-q:a", "3.5", "-map_metadata", "-1", os.path.join(OUT, name + ".ogg"))
    for name, src in SFX.items():
        run("-i", os.path.join(sfx, src + ".flac"), "-ac", "1", "-ar", "44100", "-c:a", "libvorbis", "-q:a", "4", "-map_metadata", "-1", os.path.join(OUT, name + ".ogg"))


main(sys.argv[1], sys.argv[2])
