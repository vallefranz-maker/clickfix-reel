# Kit reel Leo (ricostruito il 18/12/2026)

Il kit originale e andato perso: questa e una versione ricostruita, funzionante.

## Flow
- URL progetto Leo: https://flow.google.com/project/515787f7-2b97-497e-82b8-1b7f54f29619 (progetto "nov 15 - 12:49")
- Impostazioni: Video, Riferimenti, 9:16, Omni 1.2 Flash, 720p, 10 s, x1 (30 crediti). Lunghezza massima di una clip in Flow: 15 s (60 crediti)
- Riferimenti gia caricati nel progetto: 1000216353.jpg (primo piano Leo), 1000216354.jpg, 1000216355.jpg (negozio). "+" -> scegli asset -> "Aggiungi al prompt". Per i pack esterni solo 1000216353.jpg (+ foto "image.jpg" di Corso di Porta Nuova se all'aperto).
- Scarico: apri la clip -> icona download -> 1080p (l'upscaling richiede qualche minuto) -> file in Download.
- DURATA REEL: 20 secondi (richiesta di Francesco del 25/12/2026). Si fa in 2 passi: (1) generazione 10 s col PROMPT_FLOW (30 crediti); (2) nell'editor della clip, pulsante "+" a destra della timeline -> "Estendi", con il PROMPT_ESTENSIONE (secondo atto, stesso ambiente e stesso dispositivo, +10 s, altri 30 crediti). Scarica la clip estesa da 20 s in 1080p. Totale normale: 2 chiamate / 60 crediti. Se Estendi non funziona, genera un secondo blocco da 10 s e uniscili con ffmpeg concat.
- Rigenerazione: solo se l'atto 1 e' chiaramente sbagliato, PRIMA di estendere.

## Montaggio
    ./monta.sh clip.mp4 "Testo 1" "Testo 2" output.mp4 [genere]
- Richiede python3 con pillow e numpy, ffmpeg. Se la clip non ha audio, rimuovere "[0:a]" dall'amix.
- La durata e' letta dalla clip (10 o 20 s). Con 20 s: banner blu dal secondo 16 a fine video, Testo 1 da 0,3 s a circa 10,4 s, Testo 2 da circa 10,9 a 15,9 s (max ~22 caratteri), logo Clickfix in basso a destra.
- music.py genera una base originale con 14 stili diversi (lofi pop uke epico funk synth chip bossa swing ska march pizz elec suspense), scelti dalle parole chiave dell'etichetta del genere (es. "funk leggero" -> funk) e lunga quanto la clip. Passa a monta.sh l'etichetta del genere scelta dallo script di regia.
- Peso finale < 20 MB: alza CRF (es. CRF=26 ./monta.sh ...).

## Pubblicazione
Vedi prompt della scheduled task: i file vanno in reels/ del repo vallefranz-maker/clickfix-reel (<data>.mp4, .txt, _tiktok.txt, _youtube.json) insieme ad automation/state.json.

## Banner blu finale (23/12/2026, richiesta di Francesco)
monta.sh aggiunge in automatico, in basso dal secondo 7,3 alla fine, il pannello blu come nei primi reel (logo Clickfix, "Riparazioni smartphone, tablet, PC e console", "Corso di Porta Nuova 34 · Milano", pulsante clickfix.store), generato da render_overlay.py (panel.png). Occupa solo la parte bassa (da y=1020): scegli/inquadra la clip in modo che il muso di Leo resti sopra. Il Testo 2 compare 5-7,4 s. Non rimuovere il banner.


## Rotazione scene e musiche (25/12/2026, richiesta di Francesco)
Le scene stanno in automation/scenes.json (16 scene, dispositivi sempre diversi: console, PC, portatile, tablet, smartphone, controller, stampante, pacchi, smartwatch, cuffie...). Il negozio compare circa 1 volta su 4. leo_director.py non ripete lo stesso dispositivo negli ultimi 3 reel ne' la stessa scena negli ultimi 8, e non ripete i generi musicali delle ultime 6 tracce. Non rifare mai la scena del reel precedente.
