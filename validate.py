#!/usr/bin/env python3
"""Validador do games.json do ViraJogo 2.0.

Uso:
    python3 validate.py [caminho/para/games.json]

Verifica:
  - JSON válido e estrutura geral (meta, config, games);
  - IDs únicos de jogos, baralhos e cartas;
  - campos obrigatórios de jogo, baralho e carta;
  - conteúdo específico obrigatório por tipo de carta (perguntas, respostas,
    pistas, palavras proibidas, afirmações etc.), com respostas não vazias e
    com formato correto (números, booleanos, listas);
  - contagens declaradas (cardCount, difficultyMix) conferem com as cartas;
  - pelo menos 150 cartas por jogo e presença das três dificuldades;
  - todas as cartas da versão 1.0 foram preservadas (impressão digital do
    conteúdo original embutida neste script).
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAMES_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "games.json"
SCHEMA_PATH = HERE / "validation-schema.json"

LEGACY_FINGERPRINTS = {
  "mimica": [
    "ddc0059086716ef6",
    "7f731ff3400aa16f",
    "f3cb848a5f8abe5c",
    "2dc9ee29be37d9cf",
    "471d70e04dd8e083",
    "d4087375f4773477",
    "aff21245bb98af4c",
    "c39b436fac0bd502",
    "ed829774987df1e4",
    "11e879782c6009ba",
    "d664cc4781c08260",
    "cc6d70e3629ca800",
    "fb04909908e92871",
    "2cf7279a61e793a2",
    "7318af99a2c202e8",
    "382068c3c15e4893",
    "5194bad536f89d9e",
    "38c6820813105cd1",
    "a2958b16e7cf0522",
    "dc6265b4e47dc70c",
    "cd6539ec44b7b8ec",
    "10b610805f554a90",
    "cd0a8c3f1b90f57b",
    "4f10351fa9b757c7",
    "a24a3a64d61f243a",
    "fcb8aa8e0826a000",
    "457617bd0871ae98",
    "d9ff146a51334ea8",
    "14c388d39c0d9094",
    "699940bf6b1ca032"
  ],
  "proibida": [
    "303f47dc59a5cdfe",
    "0e9ae805dba25a30",
    "37058fbb49ae762b",
    "838a0d6d6a0478ba",
    "75287dfd86a65baf",
    "0bb13e31e39d6c99",
    "7a6f4b053da34c9b",
    "cbc91266e6241b30",
    "40caec24c0d55e4e",
    "c0225555e8911e32",
    "a3678c439a7f16ba",
    "04eb4a82200a824f",
    "64181a56491d5438",
    "2a23d3e85dbba296",
    "73313d6fc0c03dd5"
  ],
  "quem-sou": [
    "99369a787e55b410",
    "e5abccbd2e1baca2",
    "f0dfddfc96a3360f",
    "43d925bcc9b1b3e6",
    "c57eafacc954e49f",
    "78bbdbb89425990e",
    "9aa597ddcbd9f5a7",
    "69b5750c941a770c",
    "d477d2472250ef1a",
    "7af9a9cd08a3903c",
    "df13ad11cf8f7b08",
    "0311d59ccaf86497",
    "57ec0809568a25a4",
    "8c4b8c462b61f12b",
    "7f9064b28ecfffa9"
  ],
  "respostas": [
    "3ee503482b7790bd",
    "626c32572b002576",
    "ad80c33fb0a67a9d",
    "f7ae183d236a4754",
    "a8e6bc0e42a79614",
    "197cef87df8eca81",
    "8e8a7ff3c69c3ac6",
    "6a3cd33bb375a806",
    "2b118d3c8678aa89",
    "9b56149fd5a52f45",
    "628c6096b62c5cf1",
    "028cde9c82335cf3",
    "7c69813456233369",
    "07132f4cd98065bf",
    "8aa0918d1eb9c17b",
    "8b83815941eda72f",
    "8541e21c486aaf38",
    "9829ed2855fc4d2f",
    "8f34f07aae7d8893",
    "5f936e2011336dfb",
    "af715399f19d4a7e",
    "a3efad07e8fc8b00",
    "8158c9a0b47e08a6",
    "87045d1a859e6964",
    "b4344d1c06dd8bbf"
  ],
  "limite": [
    "44d8bebf60ad3b28",
    "b769bbda41dfe674",
    "e4002b2ed038338d",
    "0db2889d13ace523",
    "20c274de6324676c",
    "794a4267f6ca68b6",
    "18de60682cc145d4",
    "8578cdd2ecc1ced9",
    "e7e2843b07213752",
    "cd10d6088fa7cc44",
    "8d26250a1fb83344",
    "99c6f98be3daaa36",
    "e063b7913ed760a6",
    "de338b180194d78f",
    "e419615f52a5e4ca"
  ],
  "notas": [
    "e6b2321d00fee16a",
    "f2d745b979c719c9",
    "187b757efc17a1ae",
    "b49564144f56016d",
    "88719aca993dde66",
    "ebadb0cc68ba7152",
    "f832812d64b627af",
    "18ee31cd817cbb85",
    "9ab064e96de11c8b",
    "f0bcedc1ea52ec0a",
    "c385d4b287dc28e7",
    "14ad95c6e756d982",
    "ecbb4f8b638af947",
    "9d1ea5a31232fe6e",
    "e423aff9b8e5df40"
  ],
  "onde-estou": [
    "abf5ca51f4a141df",
    "42939d598ab04c3f",
    "37ed2c600c8a4216",
    "0a03f05f80924950",
    "9ce21b9e8ac92aeb",
    "043427be16988cf3",
    "edb9fc2528c7d00e",
    "596bd61a5c20088e"
  ],
  "mega-senha": [
    "9b2c8563fa4d8841",
    "408ed70dc5b13103",
    "b0da1e20ef111b71",
    "d2759e506c6c8217",
    "bfe5f85d657274ee",
    "36df10614be31499",
    "4075f360b212901e",
    "84e7b09ac8feb3c3",
    "bc477307b1d33b6d",
    "5b2b7666ec0f5dba",
    "1df26e4ebbd895af",
    "49026e06e721a351",
    "efaf5f95e898de15",
    "5212c6a701c63b52",
    "5006dd27e2b6b648",
    "fe25e91a421c7a06",
    "0a554fa7e5d08ea7",
    "d9d5f77d617a71b3",
    "1959f778e66a15a2",
    "1cd5403104467aa2"
  ],
  "eu-duvido": [
    "b404a4dd5393475b",
    "5e07df78871a62e6",
    "0c47c01422f4a224",
    "3501e1434c6ca22a",
    "8eb93643a9743919"
  ]
}

REQUIRED_META = ["title", "version", "language", "description", "contentPolicy", "scoringNote"]
REQUIRED_CONFIG = ["teams", "scoring", "durations", "timers", "rules"]
REQUIRED_GAME = ["id", "title", "subtitle", "icon", "color", "category", "players", "duration",
                 "difficulty", "ageRange", "objective", "setup", "steps", "scoring", "deck"]
REQUIRED_DECK = ["id", "name", "description", "cardCount", "categories", "difficultyMix", "cards"]
REQUIRED_CARD = ["id", "type", "category", "difficulty", "ageRange", "theme", "estimatedDuration", "content"]
DIFFICULTIES = {"facil", "medio", "dificil"}
AGE_RANGES = {"6+", "8+", "10+", "12+"}
CARD_TYPES = {"mimica", "proibida", "quem-sou", "respostas", "limite", "notas",
              "onde-estou", "mega-senha", "eu-duvido"}

# Campos de content obrigatórios e tipos esperados por tipo de carta.
CONTENT_RULES = {
    "mimica": {"prompt": "texto"},
    "proibida": {"prompt": "texto", "forbidden": "lista_texto", "hint": "texto"},
    "quem-sou": {"identity": "texto", "hint": "texto"},
    "respostas": {"question": "texto", "answer": "texto", "points": "inteiro"},
    "limite": {"question": "texto", "answer": "numero", "unit": "texto", "fact": "texto"},
    "notas": {"prompt": "texto", "axis": "texto"},
    "onde-estou": {"place": "texto", "clues": "lista_texto", "extra": "texto"},
    "mega-senha": {"password": "texto"},
    "eu-duvido": {"statement": "texto", "answer": "booleano", "explanation": "texto"},
}
# Campos de content opcionais aceitos por tipo.
CONTENT_OPTIONAL = {
    "respostas": {"explanation": "texto"},
    "mega-senha": {"hint": "texto"},
}
MIN_CARDS_PER_GAME = 150


def is_text(v):
    return isinstance(v, str) and v.strip() != ""


def check_value(value, kind):
    if kind == "texto":
        return is_text(value)
    if kind == "lista_texto":
        return isinstance(value, list) and len(value) >= 3 and all(is_text(x) for x in value)
    if kind == "inteiro":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "numero":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if kind == "booleano":
        return isinstance(value, bool)
    return False


def fingerprint(content):
    blob = json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:16]


def main():
    errors = []
    warnings = []

    if not GAMES_PATH.exists():
        print(f"ERRO: arquivo não encontrado: {GAMES_PATH}")
        return 1
    try:
        data = json.loads(GAMES_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERRO: JSON inválido: {exc}")
        return 1

    if not isinstance(data, dict):
        print("ERRO: a raiz do games.json deve ser um objeto.")
        return 1

    # Schema de validação presente e legível
    if not SCHEMA_PATH.exists():
        errors.append("validation-schema.json não encontrado ao lado de validate.py")
    else:
        try:
            json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"validation-schema.json inválido: {exc}")

    # meta
    meta = data.get("meta", {})
    if not isinstance(meta, dict):
        errors.append("meta ausente ou inválido")
        meta = {}
    for k in REQUIRED_META:
        if k not in meta:
            errors.append(f"meta: campo obrigatório ausente '{k}'")
    if meta.get("title") != "ViraJogo":
        errors.append("meta.title deve ser 'ViraJogo'")
    if meta.get("version") != "2.0.0":
        errors.append("meta.version deve ser '2.0.0'")
    if meta.get("language") != "pt-BR":
        errors.append("meta.language deve ser 'pt-BR'")
    cp = meta.get("contentPolicy")
    if not isinstance(cp, dict) or not is_text(cp.get("audience")) or not isinstance(cp.get("avoid"), list):
        errors.append("meta.contentPolicy deve conter audience e avoid[]")

    # config
    config = data.get("config", {})
    if not isinstance(config, dict):
        errors.append("config ausente ou inválido")
        config = {}
    for k in REQUIRED_CONFIG:
        if k not in config:
            errors.append(f"config: campo obrigatório ausente '{k}'")
    timers = config.get("timers", {}) if isinstance(config.get("timers"), dict) else {}
    scoring = config.get("scoring", {}) if isinstance(config.get("scoring"), dict) else {}
    for k in ("pointsToWin", "pointsPerCorrect", "exactAnswerBonus", "maxRoundPoints", "penaltyPoints"):
        if k in scoring and (not isinstance(scoring[k], (int, float)) or isinstance(scoring[k], bool)):
            errors.append(f"config.scoring.{k} deve ser numérico")
    if not isinstance(scoring.get("quizPoints"), dict):
        errors.append("config.scoring.quizPoints ausente")

    # games
    games = data.get("games")
    if not isinstance(games, list) or not games:
        print("ERRO: 'games' deve ser uma lista não vazia.")
        return 1

    game_ids = set()
    deck_ids = set()
    card_ids = set()
    total_cards = 0
    report = []
    legacy_found = {gid: 0 for gid in LEGACY_FINGERPRINTS}

    for gi, game in enumerate(games):
        if not isinstance(game, dict):
            errors.append(f"games[{gi}] não é um objeto")
            continue
        gid = game.get("id", f"games[{gi}]")
        for k in REQUIRED_GAME:
            if k not in game:
                errors.append(f"jogo '{gid}': campo obrigatório ausente '{k}'")
        if gid in game_ids:
            errors.append(f"id de jogo duplicado: '{gid}'")
        game_ids.add(gid)
        if game.get("ageRange") not in AGE_RANGES:
            errors.append(f"jogo '{gid}': ageRange inválido ({game.get('ageRange')!r})")
        if not isinstance(game.get("steps"), list) or not game.get("steps"):
            errors.append(f"jogo '{gid}': steps deve ser uma lista não vazia")
        if gid not in timers:
            errors.append(f"config.timers: falta configuração de tempo para o jogo '{gid}'")

        deck = game.get("deck")
        if not isinstance(deck, dict):
            errors.append(f"jogo '{gid}': deck ausente ou inválido")
            continue
        for k in REQUIRED_DECK:
            if k not in deck:
                errors.append(f"jogo '{gid}' deck: campo obrigatório ausente '{k}'")
        did = deck.get("id")
        if did in deck_ids:
            errors.append(f"id de baralho duplicado: '{did}'")
        deck_ids.add(did)

        cards = deck.get("cards")
        if not isinstance(cards, list):
            errors.append(f"jogo '{gid}': deck.cards deve ser uma lista")
            continue

        if deck.get("cardCount") != len(cards):
            errors.append(f"jogo '{gid}': deck.cardCount={deck.get('cardCount')} difere do total real {len(cards)}")
        if len(cards) < MIN_CARDS_PER_GAME:
            errors.append(f"jogo '{gid}': apenas {len(cards)} cartas (mínimo {MIN_CARDS_PER_GAME})")

        mix = {"facil": 0, "medio": 0, "dificil": 0}
        cats_found = set()
        type_counts = {}

        for ci, card in enumerate(cards):
            where = f"{gid}.cards[{ci}]"
            if not isinstance(card, dict):
                errors.append(f"{where}: carta não é um objeto")
                continue
            cid = card.get("id", where)
            for k in REQUIRED_CARD:
                if k not in card:
                    errors.append(f"{where}: campo obrigatório ausente '{k}'")
            if cid in card_ids:
                errors.append(f"id de carta duplicado: '{cid}'")
            card_ids.add(cid)
            if not isinstance(cid, str) or not cid.startswith(f"{gid}-"):
                errors.append(f"{where}: id '{cid}' deve começar com '{gid}-'")
            ctype = card.get("type")
            if ctype not in CARD_TYPES:
                errors.append(f"{where}: type inválido ({ctype!r})")
                continue
            if ctype != gid:
                errors.append(f"{where}: type '{ctype}' difere do jogo '{gid}'")
            if card.get("difficulty") not in DIFFICULTIES:
                errors.append(f"{where}: difficulty inválida ({card.get('difficulty')!r})")
            else:
                mix[card["difficulty"]] += 1
            if card.get("ageRange") not in AGE_RANGES:
                errors.append(f"{where}: ageRange inválido ({card.get('ageRange')!r})")
            if not is_text(card.get("category")):
                errors.append(f"{where}: category vazia")
            else:
                cats_found.add(card["category"])
            if not is_text(card.get("theme")):
                errors.append(f"{where}: theme vazio")
            est = card.get("estimatedDuration")
            if not isinstance(est, int) or isinstance(est, bool) or not (10 <= est <= 300):
                errors.append(f"{where}: estimatedDuration deve ser inteiro entre 10 e 300")

            content = card.get("content")
            if not isinstance(content, dict) or not content:
                errors.append(f"{where}: content ausente ou vazio")
                continue
            rules = CONTENT_RULES.get(ctype, {})
            optional = CONTENT_OPTIONAL.get(ctype, {})
            allowed = set(rules) | set(optional)
            for field, kind in rules.items():
                if field not in content:
                    errors.append(f"{where}: content.{field} obrigatório ausente")
                elif not check_value(content[field], kind):
                    errors.append(f"{where}: content.{field} com formato inválido ({kind})")
            for field, kind in optional.items():
                if field in content and not check_value(content[field], kind):
                    errors.append(f"{where}: content.{field} com formato inválido ({kind})")
            for field in content:
                if field not in allowed:
                    errors.append(f"{where}: content.{field} não é permitido para o tipo '{ctype}'")
            if ctype == "respostas" and isinstance(content.get("points"), int):
                if not (100 <= content["points"] <= 500):
                    errors.append(f"{where}: content.points deve estar entre 100 e 500")
            if ctype == "proibida" and isinstance(content.get("forbidden"), list):
                lowered = [w.strip().lower() for w in content["forbidden"] if is_text(w)]
                if len(set(lowered)) != len(lowered):
                    errors.append(f"{where}: content.forbidden contém termos repetidos")
            if ctype == "onde-estou" and isinstance(content.get("clues"), list):
                if len(content["clues"]) < 3:
                    errors.append(f"{where}: content.clues precisa de ao menos 3 pistas")

            # preservação das cartas antigas
            fp = fingerprint(content)
            if gid in LEGACY_FINGERPRINTS and fp in LEGACY_FINGERPRINTS[gid]:
                legacy_found[gid] += 1

            type_counts[ctype] = type_counts.get(ctype, 0) + 1

        for d in ("facil", "medio", "dificil"):
            if mix[d] == 0:
                errors.append(f"jogo '{gid}': nenhuma carta de dificuldade '{d}'")
        declared_mix = deck.get("difficultyMix")
        if declared_mix != mix:
            errors.append(f"jogo '{gid}': difficultyMix declarado {declared_mix} difere do real {mix}")
        declared_cats = deck.get("categories")
        if not isinstance(declared_cats, list) or set(declared_cats) != cats_found:
            errors.append(f"jogo '{gid}': categories declaradas diferem das categorias das cartas")

        total_cards += len(cards)
        report.append({
            "id": gid, "title": game.get("title"), "cards": len(cards),
            "legacy": len(LEGACY_FINGERPRINTS.get(gid, [])),
            "legacy_found": legacy_found.get(gid, 0), "mix": mix,
        })

    # Todas as cartas antigas preservadas?
    for gid, fps in LEGACY_FINGERPRINTS.items():
        expected = len(fps)
        got = legacy_found.get(gid, 0)
        if expected and got < expected:
            errors.append(f"jogo '{gid}': {expected - got} de {expected} cartas antigas não foram encontradas no novo formato")

    # Relatório
    print("=" * 64)
    print("RELATÓRIO DE VALIDAÇÃO — ViraJogo games.json")
    print("=" * 64)
    print(f"Arquivo: {GAMES_PATH}")
    print(f"Versão: {meta.get('version')} | Idioma: {meta.get('language')}")
    print("-" * 64)
    print(f"{'Jogo':12s} {'Cartas':>7s} {'Antigas':>8s} {'Fácil':>6s} {'Médio':>6s} {'Difícil':>7s}")
    for r in report:
        print(f"{r['id']:12s} {r['cards']:7d} {r['legacy_found']:3d}/{r['legacy']:<4d} "
              f"{r['mix']['facil']:6d} {r['mix']['medio']:6d} {r['mix']['dificil']:7d}")
    print("-" * 64)
    old_total = sum(len(v) for v in LEGACY_FINGERPRINTS.values())
    old_found = sum(legacy_found.values())
    print(f"Jogos: {len(games)} | Total de cartas: {total_cards} | Cartas antigas preservadas: {old_found}/{old_total}")
    print(f"IDs únicos de cartas: {len(card_ids)} | IDs únicos de jogos: {len(game_ids)}")
    print("-" * 64)
    if warnings:
        for w in warnings:
            print(f"AVISO: {w}")
    if errors:
        print(f"RESULTADO: FALHOU com {len(errors)} erro(s)")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("RESULTADO: OK — todas as verificações passaram.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
