"""Insère le plan « carte » (monde -> pays -> village) dans un épisode monté: la carte remplace l'image entre a et a+durée, le son (narration, bruitages) continue.
    python3 inserer_carte.py episode.mp4 sortie.mp4 --debut 2.6 [--carte monde/carte/carte_insert.mp4]"""
import argparse, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("episode"); ap.add_argument("sortie")
ap.add_argument("--debut", type=float, default=2.6)
ap.add_argument("--carte", default=os.path.join(HERE, "carte", "carte_insert.mp4"))
a = ap.parse_args()
d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.carte]))
fc = f"[1:v]scale=1080:1920,setpts=PTS-STARTPTS+{a.debut}/TB,format=yuv420p[c];[0:v][c]overlay=enable='between(t,{a.debut},{a.debut + d})':eof_action=pass:format=auto[v]"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.episode, "-i", a.carte, "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "copy", "-movflags", "+faststart", a.sortie], check=True)
print(f"carte ({d:.1f} s) insérée à {a.debut} s -> {a.sortie}")
