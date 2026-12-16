"""Monta le viste del doppiatore 03 con ffmpeg e Segoe UI di Windows.

    python Tools/confronto_passo.py Saved/ProveAstra/Prima Saved/ProveAstra/Dopo Saved/ProveAstra/Confronto
    python Tools/confronto_passo.py Saved/ProveAstra/Svolta03 Saved/ProveAstra/Nuova017 Saved/ProveAstra/ConsegnaNuova017 --frenate --play
    python Tools/confronto_passo.py --solo-gioco24 Saved/ProveAstra/Scatto24 Saved/ProveAstra/Consegna24
    python Tools/confronto_passo.py --gesti24 Saved/ProveAstra/GestiBase Saved/ProveAstra/GestiNuovi Saved/ProveAstra/ConfrontoGesti24
    python Tools/confronto_passo.py --appoggi24 Saved/ProveAstra/Slancio03 Saved/ProveAstra/GestiNuovi Saved/ProveAstra/ConfrontoGesti24
    python Tools/confronto_passo.py --ciocche24 Saved/ProveAstra/Ciocche03 Saved/ProveAstra/Dettagli03
"""

import argparse
import json
import os
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

from misura_passo import compare


FPS = 30
# Vista, intervallo [inizio, fine), ripetizioni per fotogramma, titolo.
# Le due viste longitudinali si fermano prima che l'attore si giri.
CHAPTERS = (
    ("side", 0, 255, 1, "Profilo  ·  Dal primo passo al salto"),
    ("front", 0, 150, 1, "Movimento di fronte"),
    ("back", 0, 150, 1, "Movimento di spalle"),
    ("feet", 24, 216, 1, "Appoggi  ·  Dal primo passo all’inversione"),
    ("feet", 24, 216, 2, "Appoggi  ·  Rallentatore"),
    ("face", 0, 90, 1, "Volto  ·  Voce di prova"),
    ("cloth", 0, 90, 1, "Tessuto  ·  Cardigan e maniche"),
)
BRAKING_CHAPTERS = (
    ("side", 0, 255, 1, "Profilo  ·  Dal primo passo al salto"),
    ("track", 30, 113, 2, "Dal cammino alla corsa  ·  Spalle, testa e polsi"),
    ("track", 108, 174, 2, "Dalla corsa alla frenata"),
    ("back", 175, 216, 2, "In diagonale  ·  Il cambio di direzione"),
    ("feet", 125, 216, 2, "Dettaglio  ·  Gli appoggi dei piedi"),
)
ACTING_MOVIE = "03-gesti-24.mp4"
STEP_CHAPTERS = (
    ("play24", 46, 70, 2, "Dal cammino alla corsa"),
    ("play24", 46, 70, 2, "Dettaglio  ·  Il tallone in accelerazione"),
    ("play24", 120, 144, 2, "Dettaglio  ·  Il piede di richiamo"),
    ("play24", 144, 168, 2, "Inversioni  ·  Il contrappeso delle braccia"),
    ("play24", 170, 194, 2, "Dalla diagonale allo scatto"),
    ("play24", 223, 247, 2, "Dettaglio  ·  La frenata e il recupero"),
)
ACTING_CHAPTERS = (
    ("acting24", 0, 288, 1, "Braccia, mani e viso  ·  La scena intera"),
    ("acting24", 36, 72, 2, "Dal passo alla corsa  ·  Spalla e gomito"),
    ("acting24", 78, 114, 2, "Prima frenata  ·  Le mani si aprono"),
    ("acting24", 128, 164, 2, "Cambio di direzione  ·  Le braccia in diagonale"),
    ("acting24", 170, 206, 2, "Ripartenza  ·  Il movimento del polso"),
    ("acting24", 216, 256, 2, "Seconda frenata  ·  Dal gesto alla posa"),
    ("acting24", 256, 288, 2, "Primo piano  ·  Lo sguardo e le sopracciglia"),
)
LOCKS_CHAPTERS = (
    ("locks24", 0, 288, 1, "Doppiatore 03  ·  La scena intera"),
    ("locks24", 32, 56, 2, "La manica"),
    ("locks24", 56, 84, 2, "Corsa di profilo"),
    ("locks24", 84, 114, 2, "Il contraccolpo"),
    ("locks24", 136, 160, 2, "In diagonale"),
    ("locks24", 178, 230, 2, "Le ciocche"),
    ("locks24", 230, 247, 2, "La frenata"),
    ("locks24", 247, 288, 2, "Lo sguardo"),
)
TOKENS = json.loads((Path(__file__).resolve().parents[1] / "Data/ui-token.json").read_text(encoding="utf-8"))
COLORS = {key: "0x" + value[1:] for key, value in TOKENS["colors"].items()}
FONT = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts" / "seguisb.ttf"


def graphics(index, chapter, total, reports, fps=FPS):
    view, start_frame, end_frame, repeat, title = chapter
    feet = view == "feet"
    acting = view == "acting24"
    steps = view == "play24"
    width, canvas = (1600, 864) if steps else (1920, 864) if acting else (1280, 720)
    half = width // 2
    # Scala identica a destra e sinistra. Per i gesti teniamo l'intero campo, anche
    # sulle dita aperte. Stringiamo su 1152 px solo in corsa e su 960 px per il viso.
    height = 360 if feet else 600
    if acting:
        height = 720 if start_frame == 256 else 600 if start_frame in (36, 170) else 540
    if steps:
        height = 720
    margin = (canvas - height) // 2
    body, heading = ("dialogue", "title") if fps == 24 else ("body", "dialogue")
    gap = 37 if fps == 24 else 29

    def label(text, x, center, size, color="text"):
        font = FONT.as_posix().replace(":", r"\:")
        return (f"drawtext=fontfile='{font}':text='{text}':fontsize={TOKENS['textSizes'][size]}:"
                f"fontcolor={COLORS[color]}:x={x}:y={center}-text_h/2:expansion=none")

    def box(x, y, w, h, color):
        return f"drawbox=x={x}:y={y}:w={w}:h={h}:color={COLORS[color]}:t=fill"

    if view == "locks24":
        # La scena iniziale resta pulita. Nei dettagli si ripete ogni posa due
        # volte e si indica la velocità senza ritagliare il fotogramma originale.
        filters = [f"[0:v]fps={fps}", "setsar=1", "format=rgb24"]
        if repeat == 2:
            filters.extend([
                box(24, 650, 248, 46, "background"),
                box(24, 650, 4, 46, "action"),
                label("0,5×", 43, 673, "body", "focus"),
                label(title, 106, 673, "body"),
            ])
        return ",".join(filters + ["scale=out_color_matrix=bt709:out_range=tv", "format=yuv420p[out]"])

    stats = []
    if acting and repeat == 1:
        # Le finestre seguono gli stacchi di camera della scena intera.
        cues = ("Cammino", "Corsa", "Prima frenata", "Diagonali", "Ripartenza", "Seconda frenata", "Primo piano")
        cuts = (0, 56, 84, 114, 178, 230, 256, 288)
        cell = (width - 48) // len(cues)
        for i, (name, a, b) in enumerate(zip(cues, cuts, cuts[1:])):
            x = 24 + i * cell
            center = f"{x + (cell-8)//2}-text_w/2"
            active = f":enable='between(n,{a},{b-1})'"
            stats.extend([
                box(x, 82, cell-8, 3, "raised"),
                box(x, 82, cell-8, 3, "action") + active,
                label(name, center, 53, body, "textSecondary"),
                label(name, center, 53, body, "focus") + active,
            ])
    if feet:
        # Le fasi seguono il percorso di VoxGaitProbe. L'estratto può iniziare a metà corsa.
        phases = ("Partenza", "Cammino", "Accelerazione", "Corsa", "Frenata", "Rotazione", "Diagonale", "Inversione")
        cuts = (24, 33, 85, 98, 132, 145, 180, 198, 216)
        stages = [(name, max(a, start_frame), min(b, end_frame))
                  for name, a, b in zip(phases, cuts, cuts[1:]) if b > start_frame and a < end_frame]
        cell = 1240 // len(stages)
        for i, (phase, a, b) in enumerate(stages):
            x = 24 + i * cell
            center = f"{x + (cell-8)//2}-text_w/2"
            start, end = (a - start_frame) * repeat, (b - start_frame) * repeat
            active = f":enable='between(n,{start},{end-1})'"
            stats.extend([
                box(x, 90, cell-8, 3, "raised"),
                box(x, 90, cell-8, 3, "action") + active,
                label(phase, center, 64, "body", "textSecondary"),
                label(phase, center, 64, "body", "focus") + active,
            ])
        for column, report in enumerate(reports):
            def speed(phase):
                value = report["fasi"][phase]["scivolamento_medio_cm_s"]
                return "n.d." if value is None else f"{value:.1f} cm/s".replace(".", ",")

            x = 24 + column * 640
            stats.extend([
                box(x, 615, 592, 1, "outline"),
                label("Scivolamento medio in appoggio", x, 642, "caption", "textSecondary"),
                label("Cammino   " + speed("walk"), x, 674, "dialogue"),
                label("Corsa   " + speed("run"), x+320, 674, "dialogue"),
            ])
    # Stessa finestra nelle due versioni. Nei dettagli degli appoggi si
    # ingrandisce di 1,6 volte la parte inferiore della ripresa in gioco.
    crop = "500:450:390:270" if steps and index in (2, 3, 6) else f"ih*{half}/{height}:ih"
    views = [f"[{i}:v]crop={crop},scale={half}:{height}:flags=lanczos,"
             f"setsar=1,format=rgb24[v{i}]" for i in (0, 1)]
    filters = [
        "[v0][v1]hstack=inputs=2:shortest=1",
        f"fps={fps}",
        f"pad={width}:{canvas}:0:{margin}:color={COLORS['background']}",
        box(half-2, margin, 4, height, "background"),
        box(24, margin-gap-10, 4, 20, "outline"),
        label("PRIMA", 40, margin-gap, body, "textSecondary"),
        box(half+24, margin-gap-10, 4, 20, "action"),
        label("DOPO", half+40, margin-gap, body),
        label("VoxShow   /   Doppiatore 03", "w-text_w-24", margin-gap, body, "textSecondary"),
        label(f"{index:02} / {total:02}", 24, canvas-margin+gap, body, "focus"),
        label(title, 144 if fps == 24 else 120, canvas-margin+gap, heading),
        label("Metà velocità   0,5×" if repeat == 2 else "Tempo reale   1×",
              "w-text_w-24", canvas-margin+gap, body, "textSecondary"),
        *stats,
        "scale=out_color_matrix=bt709:out_range=tv",
        "format=yuv420p[out]",
    ]
    return ";".join(views + [",".join(filters)])


def validate(paths, chapters):
    for view, start, end, _, _ in chapters:
        size = None
        for path in paths:
            for number in range(start, end):
                image = path / view / f"frame-{number:03}.png"
                with image.open("rb") as stream:
                    header = stream.read(24)
                if len(header) < 24 or not header.startswith(b"\x89PNG\r\n\x1a\n"):
                    raise ValueError(f"PNG non valido in {image}")
                w, h = struct.unpack(">II", header[16:])
                if view in ("play", "play24", "acting24", "locks24") and (w, h) != (1280, 720):
                    raise ValueError(f"La ripresa in gioco richiede 1280 × 720 pixel in {image}")
                if w * 9 != h * 16 or (size and size != (w, h)):
                    raise ValueError(f"Servono due riprese 16:9 della stessa dimensione per {view}")
                size = (w, h)


def assemble(paths, folder, braking=False, acting=False, steps=False, locks=False):
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not FONT.is_file():
        raise ValueError("Occorrono ffmpeg nel PATH e Segoe UI Semibold di Windows")
    if locks:
        movie, sequence, fps = folder / "03-ciocche-24.mp4", LOCKS_CHAPTERS, 24
    elif steps:
        movie, sequence, fps = folder / "03-appoggi-24.mp4", STEP_CHAPTERS, 24
    elif acting:
        movie, sequence, fps = folder / "03-gesti-confronto-24.mp4", ACTING_CHAPTERS, 24
    elif braking:
        movie, sequence, fps = folder / "03-frenate.mp4", BRAKING_CHAPTERS, FPS
    else:
        movie, sequence, fps = folder / "Doppiatore-03.mp4", CHAPTERS, FPS
    if movie.exists():
        raise FileExistsError(f"Il video esiste già in {movie}")
    validate(paths, sequence[:1] if acting or locks else sequence)
    # Verifica la traiettoria anche per gli estratti. Le medie sull'intero cammino
    # e sull'intera corsa si mostrano soltanto quando il capitolo li contiene.
    probe = sequence[0][0] if fps == 24 else "feet"
    reports = compare([path / probe / "gait.csv" for path in paths], 1.5)
    if fps == 24 and any(r["fps"] != 24 or r["fasi"]["totale"]["fotogrammi"] != 288 for r in reports):
        raise ValueError("Ogni serie deve contenere 288 fotogrammi a 24 Hz")
    folder.mkdir(exist_ok=True, parents=True)
    command = [ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error", "-n", "-xerror",
               "-filter_complex_threads", "1", "-filter_threads", "1"]
    # Due soli lettori PNG alla volta. La copia finale conserva i fotogrammi già codificati.
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        work = Path(temp)
        metadata = [";FFMETADATA1", "title=VoxShow · Doppiatore 03"]
        parts = []
        offset = 0
        for index, chapter in enumerate(sequence, 1):
            view, start, end, repeat, title = chapter
            print(f"{index}/{len(sequence)}  {title}", flush=True)
            count = (end - start) * repeat
            inputs = []
            for path in paths:
                inputs += ["-threads", "1", "-framerate", f"{fps}/{repeat}", "-start_number", str(start),
                           "-i", str(path / view / "frame-%03d.png")]
            part = f"{index:02}.mp4"
            subprocess.run(command + inputs + [
                "-filter_complex", graphics(index, chapter, len(sequence), () if braking else reports, fps), "-map", "[out]",
                "-frames:v", str(count), "-an", "-c:v", "libx264", "-threads", "2", "-preset", "veryfast",
                "-crf", "16", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                str(work / part)], check=True)
            # La durata dell'MP4 è arrotondata ai millisecondi. Indicare il
            # tempo dei fotogrammi evita salti fra capitoli di durata frazionaria.
            parts.extend(("file " + part, f"duration {count / fps:.9f}"))
            metadata += ["[CHAPTER]", f"TIMEBASE=1/{fps}", f"START={offset}", f"END={offset + count}",
                         f"title={title}"]
            offset += count
        playlist, chapters = work / "parti.txt", work / "capitoli.txt"
        playlist.write_text("\n".join(parts) + "\n", encoding="utf-8")
        chapters.write_text("\n".join(metadata) + "\n", encoding="utf-8")
        subprocess.run(command + ["-f", "concat", "-i", playlist.name, "-f", "ffmetadata", "-i", chapters.name,
                                  "-map", "0:v", "-map_metadata", "1", "-map_chapters", "1", "-c", "copy",
                                  "-movflags", "+faststart", movie.name], check=True, cwd=work)
        (work / movie.name).rename(movie)
    print(f"{movie} ({offset} fotogrammi a {fps} fps)")


def show_performance(series, folder, mode="scene"):
    """Un PNG per fotogramma alla frequenza della ripresa, senza interpolazione o duplicati."""
    filename, fps, shots = {
        "scene": ("03-in-scena.mp4", FPS, (("track", 255), ("stage", 90))),
        "play": ("03-in-gioco.mp4", FPS, (("play", 360),)),
        "play24": ("03-in-gioco-24.mp4", 24, (("play24", 288),)),
        "acting24": (ACTING_MOVIE, 24, (("acting24", 288),)),
    }[mode]
    movie = folder / filename
    if movie.exists():
        raise FileExistsError(f"Il video esiste già in {movie}")
    validate((series,), [(view, 0, count, 1, "") for view, count in shots])
    folder.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        output = Path(temp) / movie.name
        command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-n", "-xerror", "-threads", "1",
                   "-f", "image2pipe", "-framerate", str(fps), "-c:v", "png", "-i", "pipe:0",
                   "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                   *(["-fps_mode", "passthrough"] if fps == 24 else []),
                   "-c:v", "libx264", "-threads", "2", "-preset", "medium", "-crf", "15",
                   "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                   "-movflags", "+faststart", str(output)]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            for view, count in shots:
                for frame in range(count):
                    encoder.stdin.write((series / view / f"frame-{frame:03}.png").read_bytes())
        if encoder.returncode:
            raise subprocess.CalledProcessError(encoder.returncode, command)
        output.rename(movie)
    print(f"{movie} ({sum(count for _, count in shots)} fotogrammi a {fps} fps)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("prima", nargs="?", type=Path, help="serie iniziale per i confronti")
    parser.add_argument("dopo", type=Path, help="serie da montare, contenente le cartelle delle viste")
    parser.add_argument("destinazione", type=Path)
    parser.add_argument("--scena", action="store_true", help="monta anche track e stage a pieno schermo dalla seconda serie")
    parser.add_argument("--frenate", action="store_true", help="confronta profilo, frenata, diagonali e appoggi in 03-frenate.mp4")
    parser.add_argument("--play", action="store_true", help="salva anche i 12 secondi della vista play in 03-in-gioco.mp4")
    parser.add_argument("--solo-gioco24", action="store_true", help="solo play24 a 24 fps in 03-in-gioco-24.mp4, senza serie iniziale")
    parser.add_argument("--gesti24", action="store_true", help="confronta due serie acting24 e salva anche la nuova a pieno schermo")
    parser.add_argument("--appoggi24", action="store_true", help="confronta i cambi di passo e i piedi in due serie play24 a metà velocità")
    parser.add_argument("--ciocche24", "--locks24", action="store_true",
                        help="monta una sola serie locks24 a tempo reale, poi i dettagli a metà velocità")
    args = parser.parse_args()
    try:
        if args.ciocche24:
            if args.prima or args.solo_gioco24 or args.scena or args.frenate or args.play or args.gesti24 or args.appoggi24:
                parser.error("--ciocche24 richiede solo una serie e la destinazione")
            assemble((args.dopo.resolve(),), args.destinazione.resolve(), locks=True)
            return
        if args.appoggi24:
            if not args.prima or args.solo_gioco24 or args.scena or args.frenate or args.play or args.gesti24:
                parser.error("--appoggi24 richiede prima, dopo e destinazione, senza altre opzioni di montaggio")
            assemble((args.prima.resolve(), args.dopo.resolve()), args.destinazione.resolve(), steps=True)
            return
        if args.gesti24:
            if not args.prima or args.solo_gioco24 or args.scena or args.frenate or args.play:
                parser.error("--gesti24 richiede prima, dopo e destinazione, senza altre opzioni di montaggio")
            folder = args.destinazione.resolve()
            if (folder / ACTING_MOVIE).exists():
                raise FileExistsError(f"Il video esiste già in {folder / ACTING_MOVIE}")
            assemble((args.prima.resolve(), args.dopo.resolve()), folder, acting=True)
            show_performance(args.dopo.resolve(), folder, "acting24")
            return
        if args.solo_gioco24:
            if args.prima or args.scena or args.frenate or args.play:
                parser.error("--solo-gioco24 richiede solo una serie e la destinazione")
            show_performance(args.dopo.resolve(), args.destinazione.resolve(), "play24")
            return
        if not args.prima:
            parser.error("per il confronto indicare prima, dopo e destinazione")
        assemble((args.prima.resolve(), args.dopo.resolve()), args.destinazione.resolve(), args.frenate)
        if args.scena:
            show_performance(args.dopo.resolve(), args.destinazione.resolve())
        if args.play:
            show_performance(args.dopo.resolve(), args.destinazione.resolve(), "play")
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
