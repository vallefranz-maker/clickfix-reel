#!/usr/bin/env python3
"""Regista video Leo (Clickfix): rotazione scene (scenes.json), dispositivi sempre diversi, anti-ripetizione musica, DRY_RUN.

DRY_RUN=true  (default): non chiama Flow, non genera video, non pubblica, NON salva lo stato.
                         Simula N cicli (DRY_RUN_CYCLES, default 3) stampando solo nei log.
DRY_RUN=false: un solo ciclo; prepara il brief (system prompt compilato) e aggiorna state.json.
               Flow va chiamato al massimo UNA volta per esecuzione, senza retry (guard in flow_call_once).
"""
import json, os, sys, copy

HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC_POOL = {  # generi adattati al sistema audio attuale (music.py genera la base; il genere guida il tono)
    "store_brand": ["lo-fi tecnico rilassato", "pop acustico solare", "funky leggero"],
    "street_rescue": ["urban pop ritmato", "jazz swing cittadino", "indie energico"],
    "dog_client": ["ukulele giocoso", "commedia pizzicato", "folk allegro"],
    "cafe_emergency": ["bossa nova ironica", "suspense comica", "lounge jazz"],
    "cinema_gaming": ["synthwave", "trailer epico ironico", "chiptune 8-bit"],
    "parcel_hero": ["marcetta allegra", "ska veloce", "funk postale"],
    "bureaucracy_saver": ["swing da ufficio", "elettronica minimal", "pop anni 80"],
}
_flow_calls = 0

def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return json.load(f)

def pick_scene(state, scenes):
    """Rotazione a indice su scenes.json: salta le scene il cui dispositivo (o id) e' tra gli ultimi usati.
    Il negozio compare circa 1 volta su 4 (e' deciso dall'ordine delle scene nel file)."""
    recent_dev = state.setdefault("recent_devices", [])[-3:]
    recent_ids = state.setdefault("recent_scenes", [])[-8:]
    n = len(scenes)
    start = state.get("scene_index", 0) % n
    for k in range(n):
        i = (start + k) % n
        sc = scenes[i]
        if sc["device"] not in recent_dev and sc["id"] not in recent_ids:
            state["scene_index"] = (i + 1) % n
            return sc
    sc = scenes[start]  # fallback: nessuna scena libera
    state["scene_index"] = (start + 1) % n
    return sc

def pick_music(scene, recent):
    """Genere mai usato nelle ultime 6 tracce, scelto dal pool della scena (poi dal pool globale)."""
    for g in scene["music"]:
        if g not in recent:
            return g
    for g in sum(MUSIC_POOL.values(), []) + sum((s["music"] for s in load("scenes.json")["scenes"]), []):
        if g not in recent:
            return g
    raise RuntimeError("nessun genere disponibile")

def build_system_prompt(pack, recent):
    t = open(os.path.join(HERE, "system_prompt.txt"), encoding="utf-8").read()
    return (t.replace("{{setting}}", pack["setting"]).replace("{{interaction}}", pack["interaction"])
             .replace("{{negative_rule}}", pack["negative_rule"]).replace("{{recent_music}}", ", ".join(recent) or "nessuna"))

def draft_outputs(pack, music):  # pack = scena
    """Bozza deterministica per il dry-run (usa scena, titolo e dispositivo di scenes.json). In produzione i 4 campi li scrive il modello con il system prompt."""
    leo = "a fluffy chocolate-brown Pomeranian named Leo (same fur color, face and size as in the reference photos)"
    flow = (f"Vertical 9:16, 10 seconds. Setting: {pack['setting']}. {leo} is the calm, ironic official technician. Device in focus: {pack['device']}. Action: {pack['interaction']} "
            f"Clear action within the first 2 seconds. {pack['negative_rule']} Photorealistic, cute and funny, high detail fur. "
            "Light sound effects only, no dialogue, no subtitles, no added text on screen.")
    cap = (f"Dal punto di vista di Leo: {pack['device']} che fa i capricci? Ti aspetto in Corso di Porta Nuova 34, Milano, o passa su clickfix.store. "
           "Video creato con IA")
    return flow, pack["title"], cap, music

def flow_call_once(prompt):
    """Unico punto di chiamata a Flow: massimo 1 per esecuzione, nessun retry."""
    global _flow_calls
    if _flow_calls >= 1:
        raise RuntimeError("Flow già chiamato in questa esecuzione: nessun retry (protezione crediti)")
    _flow_calls += 1
    raise NotImplementedError("Chiamata a Flow gestita dall'agente di produzione (1 sola volta, senza retry)")

def main():
    dry = os.environ.get("DRY_RUN", "true").lower() != "false"
    packs = load("scenes.json")["scenes"]
    real_state = load("state.json")
    state = copy.deepcopy(real_state)
    cycles = int(os.environ.get("DRY_RUN_CYCLES", "3")) if dry else 1
    print(f"[MODE] DRY_RUN={dry} cicli={cycles} (Flow NON chiamato, nessuna pubblicazione)" if dry else "[MODE] PRODUZIONE: 1 ciclo")
    for c in range(1, cycles + 1):
        pack = pick_scene(state, packs)
        music = pick_music(pack, state["recent_music"])
        flow, title, caption, mus = draft_outputs(pack, music)
        print(f"\n===== CICLO {c} | video_counter={state['video_counter']} | pack={pack['pack']} ({pack['kind']}) | scena={pack['id']} | dispositivo={pack['device']} =====")
        print(f"RECENT_MUSIC: {state['recent_music']}")
        print(f"PROMPT_FLOW (atto 1, 10 s): {flow}\nPROMPT_ESTENSIONE (atto 2, +10 s, da scrivere tu in inglese): stesso ambiente, stesso dispositivo e stesso Leo; secondo gesto/gag che sviluppa la scena e chiude con Leo che guarda in camera. Nessun nuovo ambiente, nessun testo a schermo.\nTITOLO_COPERTINA: {title}\nCAPTION: {caption}\nMUSICA: {mus}")
        if not dry:
            print("\n--- SYSTEM PROMPT COMPILATO ---\n" + build_system_prompt(pack, state["recent_music"]))
        state["video_counter"] += 1
        state["recent_music"] = (state["recent_music"] + [mus])[-6:]
        state["recent_scenes"] = (state.get("recent_scenes", []) + [pack["id"]])[-8:]
        state["recent_devices"] = (state.get("recent_devices", []) + [pack["device"]])[-3:]
    if dry:
        print("\n[DRY_RUN] state.json NON modificato.")
    else:
        json.dump(state, open(os.path.join(HERE, "state.json"), "w", encoding="utf-8"), indent=2)

if __name__ == "__main__":
    sys.exit(main())
