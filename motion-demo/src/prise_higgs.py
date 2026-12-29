"""Prises de voix avec Higgs TTS 3 (Boson AI), sur un simple processeur. Remplace prise_vox.py ; la suite de la méthode ne change pas.
Licence : gratuit pour les vidéos de créateurs, même rémunérées, à condition de créditer dans la description :
    « This audio was created with Boson AI's Higgs Audio — https://www.boson.ai/higgs-audio »
La voix part d'un enregistrement de synthèse (assets/voix) : elle n'imite personne.

Usage : python prise_higgs.py film   <dossier Higgs> depasse reference.wav prises graine...     (une prise par passage et par graine : prises/idee_<graine>_<gg>.wav)
        python prise_higgs.py liste  <dossier Higgs> travail.json dossier                      (travail.json : [{"nom", "texte", "graine", "ref", "ref_texte"}])
<dossier Higgs> : model.safetensors, tokenizer.json et config.json de huggingface.co/bosonai/higgs-tts-3-4b (9,3 Go), et higgs_audio_v2_tokenizer.json.
reference.wav est accompagné de reference.txt : les mots qu'on y entend.

Un film peut donner JEU = {passage: "balises"} ; sinon les balises sont tirées de la consigne du passage. Balises utiles :
    <|emotion:determination|> <|emotion:anger|> <|emotion:contemplation|> <|style:shouting|> <|style:whispering|>
    <|prosody:expressive_high|> <|prosody:pitch_low|>   en tête de passage ;   <|prosody:pause|>   entre deux mots.
Un passage = une émotion et quelques secondes. Un long texte avec plusieurs jeux différents se perd en route."""
import importlib, json, os, re, sys, time
import numpy as np, soundfile as sf, torch, torchaudio
import torch.nn.functional as F

N, V, BOC, EOC, SR = 8, 1026, 1024, 1025, 24000           # huit pistes de codes, 25 pas par seconde
SON = "tied.embedding.modality_embeddings.0.model."
LOT, MAXI = int(os.environ.get("LOT", 8)), int(os.environ.get("MAXI", 14))      # huit prises à la fois coûtent à peine plus qu'une ; durée la plus longue d'une prise, en secondes
CONSIGNES = [(r"cri|hurl|gueul", "<|emotion:anger|><|style:shouting|>"), (r"col[èe]re|[ée]nerv|agac|provo|moqu", "<|emotion:anger|>"), (r"chuchot|murmur", "<|style:whispering|>"),
             (r"grave|bas|calme|pos[ée]", "<|emotion:determination|><|prosody:pitch_low|>"), (r"triste|d[ée][çc]u|regret", "<|emotion:sadness|>"), (r"joie|fier|enthous", "<|emotion:enthusiasm|>")]


def balises(consigne):
    """balises de jeu tirées d'une consigne écrite en français"""
    return next((b for r, b in CONSIGNES if re.search(r, consigne.lower())), "<|emotion:determination|>") + "<|prosody:expressive_high|>"


class Higgs:
    def __init__(s, d):
        from safetensors import safe_open
        from tokenizers import Tokenizer
        from transformers import HiggsAudioV2TokenizerConfig, HiggsAudioV2TokenizerModel, Qwen3Config, Qwen3Model
        from transformers.models.qwen3.modeling_qwen3 import Qwen3RotaryEmbedding
        t = time.time(); c = json.load(open(f"{d}/config.json"))["text_config"]; c.pop("_name_or_path", None); c["rope_theta"] = c.get("rope_theta") or 1_000_000
        with torch.device("meta"): s.m = Qwen3Model(Qwen3Config(**c, attn_implementation="sdpa")).to(torch.bfloat16)
        etat, son = {}, {}
        with safe_open(f"{d}/model.safetensors", "pt") as f:
            for k in f.keys():
                if k.startswith(SON): son[k[len(SON):]] = f.get_tensor(k).float()
                elif k.startswith("body."): etat[k[5:]] = f.get_tensor(k).to(torch.bfloat16)
                elif k.startswith("tied.embedding.text_embedding."): etat["embed_tokens.weight"] = f.get_tensor(k).to(torch.bfloat16)
                elif k == "tied.embedding.modality_embeddings.0.embedding.weight": s.emb = f.get_tensor(k).to(torch.bfloat16)
        s.m.load_state_dict(etat, strict=True, assign=True); s.m.rotary_emb = Qwen3RotaryEmbedding(s.m.config); s.m.eval()
        s.son = HiggsAudioV2TokenizerModel(HiggsAudioV2TokenizerConfig.from_json_file(f"{d}/higgs_audio_v2_tokenizer.json")).float().eval()
        manque = s.son.load_state_dict(son, strict=False).missing_keys; assert not manque, manque[:4]
        s.tok = Tokenizer.from_file(f"{d}/tokenizer.json"); s.dec = torch.arange(N) * V; s.vu = {}; print(f"modèle prêt en {time.time() - t:.0f} s", flush=True)

    def ids(s, t): return s.tok.encode(t, add_special_tokens=False).ids
    def piste(s, c): return F.embedding(c + s.dec, s.emb).sum(-2)
    def code(s, p):
        """voix de référence -> codes, chaque piste décalée d'un pas"""
        if p not in s.vu:
            x, sr = sf.read(p, dtype="float32", always_2d=True); w = torch.from_numpy(x.mean(1))[None, None]; w = torchaudio.functional.resample(w, sr, SR) if sr != SR else w
            c = s.son.encode(w).audio_codes[0].T.long(); T = len(c); o = torch.full((T + N - 1, N), EOC); i = torch.arange(T + N - 1)
            for k in range(N): o[i < k, k] = BOC; o[k:k + T, k] = c[:, k]
            s.vu[p] = o
        return s.vu[p]

    def entree(s, j):
        e, n = s.m.embed_tokens, s.tok.token_to_id; L = [n("<|tts|>")]; tete = []
        if j.get("ref"): L += ([n("<|ref_text|>")] + s.ids(j["ref_texte"]) if j.get("ref_texte") else []) + [n("<|ref_audio|>")]; tete = [e(torch.tensor(L)), s.piste(s.code(j["ref"]))]; L = []
        return torch.cat(tete + [e(torch.tensor(L + [n("<|text|>")] + s.ids(j["texte"]) + [n("<|audio|>")]))])

    @torch.no_grad()
    def dit(s, J, maxi=MAXI):
        """toutes les prises de J en même temps ; rend une liste de sons à 24 kHz"""
        from transformers import DynamicCache
        t, X = time.time(), [s.entree(j) for j in J]; B, L = len(X), max(map(len, X)); E = torch.zeros(B, L, X[0].shape[-1], dtype=torch.bfloat16); M = torch.zeros(B, L + maxi * 25 + 8, dtype=torch.long)
        for b, x in enumerate(X): E[b, L - len(x):] = x; M[b, L - len(x):] = 1
        pos = (M[:, :L].cumsum(1) - 1).clamp(min=0); G = [torch.Generator().manual_seed(int(j.get("graine", 0))) for j in J]; memo = DynamicCache(config=s.m.config)
        h = s.m(inputs_embeds=E, attention_mask=M[:, :L], position_ids=pos, past_key_values=memo, use_cache=True).last_hidden_state[:, -1]; p = pos[:, -1:]; fini, reste, S = [False] * B, [None] * B, [[] for _ in J]
        for n in range(maxi * 25):
            q = F.linear(h, s.emb).float().view(B, N, V); C = torch.zeros(B, N, dtype=torch.long)
            for b, j in enumerate(J):
                if fini[b]: continue
                z = q[b] / j.get("temp", .8); z = torch.where(z < z.topk(30, -1).values[:, -1:], float("-inf"), z)      # réglages conseillés par Boson : température 0,8, top-k 30, top-p 0,8
                o, ix = z.sort(-1, descending=True); r = o.softmax(-1).cumsum(-1) > .8; r[:, 1:] = r[:, :-1].clone(); r[:, 0] = False; z = z.masked_fill(torch.zeros_like(r).scatter_(-1, ix, r), float("-inf"))
                c = torch.multinomial(z.softmax(-1), 1, generator=G[b])[:, 0]
                if n < N: c[n + 1:] = BOC
                elif reste[b] is not None: reste[b] -= 1; fini[b] = reste[b] <= 0
                elif int(c[0]) == EOC: reste[b] = N - 2
                S[b].append(c); C[b] = c
            if all(fini): break
            M[:, L + n] = 1; p = p + 1; h = s.m(inputs_embeds=s.piste(C)[:, None], attention_mask=M[:, :L + n + 1], position_ids=p, past_key_values=memo, use_cache=True).last_hidden_state[:, -1]
        W = []
        for b, c in enumerate(S):
            c = torch.stack(c); T = len(c) - N + 1; r = torch.stack([c[k:k + T, k] for k in range(N)], 1); f = (r >= BOC).any(1).nonzero(); r = r[:int(f[0])] if len(f) else r; W.append(s.son.decode(r.T[None]).audio_values[0, 0].numpy())
            if not fini[b]: print("  attention, prise non terminée :", J[b]["nom"])
        print(f"{B} prises, {sum(map(len, W)) / SR:.1f} s de son en {time.time() - t:.0f} s", flush=True); return W


if __name__ == "__main__":
    torch.set_num_threads(int(os.environ.get("FILS", 4))); mode, modele = sys.argv[1:3]
    if mode == "liste": J, d = json.load(open(sys.argv[3])), sys.argv[4]
    else:
        import voix_vraie as vv
        film = importlib.import_module(sys.argv[3] + "_voix"); ref, d = sys.argv[4:6]; jeux, refs = getattr(film, "JEU", {}), getattr(film, "REFS", {}); idees = [int(i) for i in os.environ["IDEES"].split(",")] if os.environ.get("IDEES") else None      # IDEES=6,13 : ne redit que ces passages
        dire = lambda a, b: " ".join(vv.dit(l) for l in film.DIRE[a:b + 1]); mots = lambda r: open(r[:-4] + ".txt").read().strip()
        J = [dict(nom=f"idee_{g}_{a:02d}", graine=g * 100 + a, texte=(jeux.get(a) or balises(jeu)) + dire(a, b), ref=refs.get(a, ref), ref_texte=mots(refs.get(a, ref))) for a, b, jeu in film.GROUPES if not idees or a in idees for g in map(int, sys.argv[6:])]
    os.makedirs(d, exist_ok=True); J.sort(key=lambda j: len(re.sub(r"<\|.*?\|>", "", j["texte"]))); h = Higgs(modele)
    for i in range(0, len(J), LOT):
        for j, w in zip(J[i:i + LOT], h.dit(J[i:i + LOT])): sf.write(f"{d}/{j['nom']}.wav", w, SR); print(f"  {j['nom']} : {len(w) / SR:.1f} s", flush=True)
