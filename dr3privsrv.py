#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DR3 本地私服（mock）—— 监听 127.0.0.1:8899
数据源: DR3PRIV_STATE (默认 /tmp/dr3_state_862.json)
"""
import json, os, sys, time, threading, datetime, urllib.parse, hashlib, random, uuid
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(os.environ.get("DR3PRIV_PORT") or os.environ.get("PORT") or "8899")
STATE_FILE = os.environ.get("DR3PRIV_STATE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
LOG_FILE = os.environ.get("DR3PRIV_LOG", "/tmp/dr3priv_requests.log")


GEN = {
    "/api/player/adjustments/getAdjustments": ("adjustments", {}),
    "/api/player/battlepass/getConfigBattlePassAccesses": ("accesses", []),
    "/api/player/battlepass/getConfigBattlePassContent": ("contents", []),
    "/api/player/battlepass/getExistsRewardsBattlePasses": ("passes", []),
    "/api/player/eventpass/getConfigEventPassAccesses": ("accesses", []),
    "/api/player/eventpass/getConfigEventPassContent": ("contents", []),
    "/api/player/eventpass/getExistsRewardsEventPasses": ("passes", []),
    "/api/player/sayakapass/getConfigSayakaPassAccesses": ("accesses", []),
    "/api/player/sayakapass/getConfigSayakaPassContent": ("contents", []),
    "/api/player/sayakapass/getSayakaPassDrawings": ("drawings", []),
    "/api/player/news/getConfigNewsConfig": ("config", {}),
    "/api/player/news/getConfigNewsContents": ("contents", []),
    "/api/player/news/getConfigNewsContentByUniqueId": ("content", {}),
    "/api/player/news/markReadNews": ("news", []),
    "/api/player/news/receiveNewsReward": ("diff", {}),
    "/api/player/localization/getConfigLocalization": ("localization", {}),
    "/api/player/localization/getConfigLocalizationByLanguage": ("localization", {}),
    "/api/player/localization/getConfigLocalizationByLanguageAndKeys": ("localization", {}),
    "/api/player/purchase/getPurchaseUnavailableProductIds": ("productIds", []),
    "/api/player/purchase/getCarxStoreLastPurchases": ("purchases", []),
    "/api/player/container/getReceivedContainers": ("receivedContainers", {}),
    "/api/player/top32/fake/getChampionships": ("championships", []),
    "/api/player/subscription/getSubscriptions": ("subscriptions", []),
    "/api/player/livery/slot/getLiverySlot": ("slot", {}),
    "/api/player/livery/slot/fillLiverySlot": ("diff", {}),
    "/api/player/livery/slot/clearLiverySlot": ("diff", {}),
    "/api/player/livery/slot/unlockLiverySlot": ("diff", {}),
    "/api/player/livery/slot/removeLiverySlot": ("diff", {}),
    "/api/player/settings/setSettings": ("diff", {}),
    "/api/player/statistics/setStatisticsByDescriptionId": ("diff", {}),
    "/api/player/adjustments/setAdjustments": ("diff", {}),
    "/api/player/setCustom": ("diff", {}),
    "/api/player/selectCar": ("diff", {}),
    "/api/player/unselectCar": ("diff", {}),
    "/api/player/nickname/changeNickname": ("diff", {}),
    "/api/player/nickname/clearNickname": ("diff", {}),
    "/api/player/nickname/existNickname": ("exists", False),
    "/api/player/inventory/moveInventory": ("diff", {}),
    "/api/player/event/pushEvents": ("diff", {}),
    "/api/player/battlepass/applyBattlePassEvents": ("diff", {}),
    "/api/player/eventpass/applyEventPassEvents": ("diff", {}),
    "/api/player/sponsors/applySponsorsContractEvents": ("diff", {}),
    "/api/player/sponsors/refreshSponsorsContractPool": ("diff", {}),
    "/api/player/sponsors/refuseSponsorsContract": ("diff", {}),
    "/api/player/sponsors/acceptSponsorsContract": ("diff", {}),
    "/api/player/sponsors/receiveSponsorsContractReward": ("diff", {}),
    "/api/player/stand/buyStandProduct": ("diff", {}),
    "/api/player/stand/buyStandProductMissingItems": ("diff", {}),
    "/api/player/stand/buyStandProducts": ("diff", {}),
    "/api/player/stand/forceStand": ("diff", {}),
    "/api/player/stand/instantStand": ("diff", {}),
    "/api/player/stand/startStand": ("diff", {}),
    "/api/player/stand/removeStandTimerStashMessage": ("diff", {}),
    "/api/player/sponsors/removeSponsorsContractTimerStashMessage": ("diff", {}),
    "/api/player/purchase/getCarxStoreLastPurchases": ("purchases", []),
    "/api/player/plastic/getPlastic": ("plastic", {}),
    "/api/player/league/receiveLeagueReward": ("diff", {}),
    "/api/player/league/receiveLeagueAdCard": ("diff", {}),
    "/api/player/league/receiveLeaguePaidCard": ("diff", {}),
    "/api/player/league/startLeagueQuestExt": ("diff", {}),
    "/api/player/league/finishLeagueQuestExt": ("diff", {}),
    "/api/player/race/finishRace": ("diff", {}),
    "/api/player/battlepass/receiveBattlePassReward": ("diff", {}),
    "/api/player/battlepass/receiveBattlePassInfinityReward": ("diff", {}),
    "/api/player/battlepass/buyBattlePassLevels": ("diff", {}),
    "/api/player/eventpass/receiveEventPassReward": ("diff", {}),
    "/api/player/eventpass/buyEventPassLevels": ("diff", {}),
    "/api/player/eventpass/buyEventPassProduct": ("diff", {}),
    "/api/player/sayakapass/receiveSayakaPassDrawingsReward": ("diff", {}),
    "/api/player/sayakapass/exchangeSayakaPassDrawingsReward": ("diff", {}),
    "/api/player/fans/receiveFansRewardForListRewards": ("diff", {}),
    "/api/player/social/media/receiveSocialMediaReward": ("diff", {}),
    "/api/player/subscription/receiveCurrentSubscriptionsDailyReward": ("diff", {}),
    "/api/player/subscription/receiveSubscriptionsDailyReward": ("diff", {}),
    "/api/player/container/receiveContainer": ("diff", {}),
    "/api/player/shop/buyShopInternalProduct": ("diff", {}),
    "/api/player/shop/bank/buyShopBankInternalProductForListRewards": ("diff", {}),
    "/api/player/shop/upgrade/buyUpgradeFeature": ("diff", {}),
    "/api/player/migrate": ("diff", {}),
    "/api/player/remove": ("diff", {}),
    "/api/v1/mobile/dr3/": ("member", {}),
    "/api/amp/debug/addMemberRating": ("member", {}),
    "/api/amp/getMember": ("member", {}),
    "/api/amp/getMemberSeason": ("member", {}),
    "/api/amp/getMemberWithRaceComplete": ("member", {}),
    "/api/amp/getMemberWithRaceCompleteSeason": ("member", {}),
    "/api/amp/getMembersWithRaceComplete": ("members", []),
    "/api/amp/getMembersWithRaceCompleteSeason": ("members", []),
    "/api/amp/searchMember": ("member", {}),
    "/api/car/applyPlayerCarTires": ("car", {}),
    "/api/car/getPlayerCar": ("car", {}),
    "/api/duels/cancelRandomSlot": ("member", {}),
    "/api/duels/createInviteSlot": ("member", {}),
    "/api/duels/createRandomSlot": ("member", {}),
    "/api/duels/debug/timerDailyEarningsDate": ("member", {}),
    "/api/duels/extendAvailableSlots": ("member", {}),
    "/api/duels/getInviteSlotRaces": ("member", {}),
    "/api/duels/getRandomSlotQueue": ("queue", 0),
    "/api/duels/getRandomSlotRaces": ("member", {}),
    "/api/duels/getRandomSlotRate": ("rate", 0),
    "/api/duels/removeInviteSlot": ("member", {}),
    "/api/duels/removeRandomSlot": ("member", {}),
    "/api/gcs/dr3/": ("country", ""),
    "/api/gcs/geo/getCountry": ("country", {}),
    "/api/marketplace/buySlot": ("slots", []),
    "/api/marketplace/cancelPersonalLot": ("slot", {}),
    "/api/marketplace/completePersonalLot": ("slot", {}),
    "/api/marketplace/debug/minusLotBought": ("bought", {}),
    "/api/marketplace/debug/minusLotLike": ("like", {}),
    "/api/marketplace/debug/plusLotBought": ("bought", {}),
    "/api/marketplace/debug/plusLotLike": ("like", {}),
    "/api/marketplace/fastPersonalLot": ("lot", {}),
    "/api/marketplace/getSlotContentCar": ("lot", {}),
    "/api/marketplace/getSlotContentNode": ("lot", {}),
    "/api/marketplace/getSlotsByCategory": ("slots", []),
    "/api/marketplace/getSlotsWithLots": ("slots", []),
    "/api/marketplace/publicPersonalLot": ("slot", {}),
    "/api/player/auth": ("auth", False),
    "/api/player/debug/addCar": ("diff", {}),
    "/api/player/debug/addInventory": ("diff", {}),
    "/api/player/debug/addInventoryNode": ("diff", {}),
    "/api/player/debug/addInventoryNodeAll": ("diff", {}),
    "/api/player/debug/addInventoryPart": ("diff", {}),
    "/api/player/debug/addInventoryPartAllToNode": ("diff", {}),
    "/api/player/debug/addPlastic": ("diff", {}),
    "/api/player/debug/addResource": ("diff", {}),
    "/api/player/debug/league/forceFinishLeagueQuest": ("leagues", []),
    "/api/player/debug/league/unlockLeague": ("league", {}),
    "/api/player/debug/league/unlockLeagueChapter": ("leagueChapter", {}),
    "/api/player/debug/league/unlockLeagueQuest": ("league", {}),
    "/api/player/debug/receiveBetaTestKit": ("reward", {}),
    "/api/player/debug/repairCar": ("diff", {}),
    "/api/player/debug/top32/fake/forceProgressStage": ("result", {}),
    "/api/player/debug/unlocked/vinyls/unlockLiveries": ("unlockedLiveries", []),
    "/api/player/debug/unlocked/vinyls/unlockVinyls": ("unlockedVinyls", []),
    "/api/player/forceTimer": ("diff", {}),
    "/api/player/getCustom": ("custom", {}),
    "/api/player/getPlayerFat": ("player", {}),
    "/api/player/login": ("login", False),
    "/api/player/migrate": ("migrate", False),
    "/api/player/remove": ("remove", False),
    "/api/player/selectCar": ("race", {}),
    "/api/player/setCustom": ("race", {}),
    "/api/player/top32/fake/completeChampionshipStage": ("championship", {}),
    "/api/player/top32/fake/finishChampionshipQualificationRace": ("championship", {}),
    "/api/player/top32/fake/finishChampionshipRace": ("championship", {}),
    "/api/player/top32/fake/getChampionship": ("championship", {}),
    "/api/player/top32/fake/getChampionships": ("championships", []),
    "/api/player/top32/fake/payRegistration": ("diff", {}),
    "/api/player/top32/fake/payRestartRace": ("diff", {}),
    "/api/player/top32/fake/receiveGoalRewards": ("rewards", {}),
    "/api/player/top32/fake/receiveStageRewards": ("rewards", {}),
    "/api/player/top32/fake/registerChampionship": ("championship", {}),
    "/api/player/top32/fake/startChampionshipQualificationRace": ("championship", {}),
    "/api/player/top32/fake/startChampionshipRace": ("championship", {}),
    "/api/v1/mobile/dr3": ("member", {}),
}

S = json.load(open(STATE_FILE))
P = S["player"]
GUID = P.get("carxId")
CARXUSER = P.get("carxUser") or "UserDEV172862"

# ---- 多账号支持 ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ACCT_FILE = os.path.join(BASE_DIR, "accounts.json")
_save_states = {}
_accts = {}
_state_lock = threading.Lock()

def _sha(p): return hashlib.sha256(("dr3salt:"+p).encode("utf-8")).hexdigest()

def _save_accts():
    try: json.dump(_accts, open(ACCT_FILE, "w"), ensure_ascii=False)
    except Exception: pass

def _load_accts():
    global _accts
    try: _accts = json.load(open(ACCT_FILE))
    except Exception: _accts = {}
    if not _accts:
        _accts = {
            "2703509128@qq.com": {"carxId": "UserDEV172862", "pass": _sha("dpx6cgy5")},
            "3696240989@qq.com": {"carxId": "UserDEV172863", "pass": _sha("yerk0718")},
        }
        _save_accts()

def _state_path(carxid):
    return os.path.join(BASE_DIR, "UserDEV" + carxid.replace("UserDEV", "") + ".json")

def _load_state_for(carxid):
    if carxid in _save_states: return _save_states[carxid]
    p = _state_path(carxid)
    try:
        s = json.load(open(p))
    except Exception:
        s = json.load(open(STATE_FILE))
    _save_states[carxid] = s
    return s

def _use_state(carxid):
    global S, P, GUID, CARXUSER
    s = _load_state_for(carxid)
    S = s; P = s["player"]; GUID = P.get("carxId"); CARXUSER = P.get("carxUser") or carxid

_extra_cache = {}
_last_save_ts = {}

def _extra_path(kind, carx):
    return os.path.join(BASE_DIR, "%s_%s.json" % (kind, carx))

def _extra_load(kind):
    try: return json.load(open(_extra_path(kind, CARXUSER)))
    except Exception: return {}

def _extra_save(kind, obj):
    try: json.dump(obj, open(_extra_path(kind, CARXUSER), "w"), ensure_ascii=False)
    except Exception: pass

def _save_state():
    try:
        nowt = time.time()
        if nowt - _last_save_ts.get(CARXUSER, 0) < 1.0: return
        _last_save_ts[CARXUSER] = nowt
        fn = _state_path(CARXUSER)
        tmp = fn + ".tmp"
        json.dump(S, open(tmp, "w"), ensure_ascii=False)
        os.replace(tmp, fn)
    except Exception: pass

def _bodyjson(raw):
    try:
        return json.loads(raw.decode("utf-8", "replace") or "{}")
    except Exception:
        return {}

def _now_iso():
    return datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

def _new_account(email, pwd):
    carxid = "UserDEV2%05d" % random.randint(0, 99999)
    tmpl = json.load(open(STATE_FILE))
    old_guid = tmpl["player"].get("carxId"); old_user = tmpl["player"].get("carxUser") or "UserDEV172862"
    txt = json.dumps(tmpl, ensure_ascii=False)
    if old_guid:
        txt = txt.replace(old_guid, str(uuid.uuid4()))
    txt = txt.replace(old_user, carxid)
    st = json.loads(txt)
    st["player"]["carxUser"] = carxid
    try: json.dump(st, open(_state_path(carxid), "w"))
    except Exception: pass
    _save_states[carxid] = st
    _accts[email] = {"carxId": carxid, "pass": _sha(pwd)}
    _save_accts()
    return carxid

_load_accts()

def now(): return datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

def log(msg):
    line = "%s %s" % (datetime.datetime.now().strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a") as f: f.write(line + "\n")
    except Exception: pass

def fat():
    return {
        "uniqueId": GUID,
        "name": P.get("name") or GUID,
        "state": P.get("state") or {},
        "resources": P.get("resources") or {},
        "sponsors": P.get("sponsors"),
        "sponsorsReputations": P.get("sponsorsReputations") or {"reputations": []},
        "unlockedFeatures": P.get("unlockedFeatures"),
        "upgradedFeatures": P.get("upgradedFeatures"),
        "boughtProducts": P.get("boughtProducts"),
        "receivedContainers": P.get("receivedContainers"),
        "timers": P.get("timers"),
        "subscriptions": {"subscriptions": []},
        "inventory": S.get("inventory") or {},
        "cars": [{"uniqueId": c.get("uniqueId"), "descriptionId": c.get("descriptionId")} for c in (S.get("cars") or [])],
        "carsVolumes": [{"uniqueId": c.get("uniqueId"), "descriptionId": c.get("descriptionId"), "volume": c.get("volume", 0)} for c in (S.get("cars") or [])],
        "stands": S.get("stands") or [],
    }

def livery_hashes(slots):
    return [{"descriptionId": s.get("descriptionId"),
             "hash": ((s.get("liveryState") or {}).get("hash") or "")} for s in (slots or [])]

def unlocked_livery_slots():
    return {"ownerId": GUID, "data": {"slots": []}}

def duels_state():
    member = {
        "ownerId": GUID,
        "dailyEarnings": 0,
        "dailyEarningsDate": (datetime.date.today() + datetime.timedelta(days=1)).isoformat() + "T00:00:00",
        "availableSlots": 5,
        "inviteSlots": {"slots": []},
        "randomSlots": {"slots": []},
    }
    return {"member": member, "slots": [], "slotsMeta": [], "races": []}


# ================= 多人联机（Duels 幽灵对战） =================
DUELS_FILE = os.path.join(BASE_DIR, "duels.json")
DUELS = {"slots": {}, "races": {}, "ghosts": {}}

def _duels_load():
    global DUELS
    try:
        j = json.load(open(DUELS_FILE))
        if isinstance(j, dict):
            DUELS = j
            DUELS.setdefault("slots", {}); DUELS.setdefault("races", {}); DUELS.setdefault("ghosts", {})
            return
    except Exception:
        pass
    DUELS = {"slots": {}, "races": {}, "ghosts": {}}

def _duels_save():
    try:
        tmp = DUELS_FILE + ".tmp"
        json.dump(DUELS, open(tmp, "w"), ensure_ascii=False)
        os.replace(tmp, DUELS_FILE)
    except Exception:
        pass

def duel_nickname():
    try:
        for em, a in (_accts or {}).items():
            if (a or {}).get("carxId") == CARXUSER:
                return em
    except Exception:
        pass
    return P.get("name") or CARXUSER

def duel_member():
    return {
        "ownerId": GUID,
        "dailyEarnings": 0,
        "dailyEarningsDate": (datetime.date.today() + datetime.timedelta(days=1)).isoformat() + "T00:00:00",
        "availableSlots": 5,
        "inviteSlots": {"slots": []},
        "randomSlots": {"slots": []},
    }

def duel_slot_api(s):
    races = []
    for rid in (s.get("raceIds") or []):
        r = (DUELS.get("races") or {}).get(rid)
        if r:
            races.append({"uniqueId": rid, "startDate": r.get("created") or _now_iso(), "finishDate": "0001-01-01T00:00:00"})
    return {"uniqueId": s.get("uniqueId"), "races": {"races": races}, "raceUniqueId": s.get("raceUniqueId") or "00000000-0000-0000-0000-000000000000"}

def duel_meta_api(s):
    return {"members": [{"ownerId": m.get("ownerId"), "ownerNickname": m.get("nickname") or ""} for m in (s.get("members") or [])]}

def duel_race_api(r):
    ms = []
    for m in (r.get("members") or []):
        ms.append({"ownerId": m.get("ownerId"), "ownerNickname": m.get("nickname") or "",
                   "leaderAttempt": m.get("leader") or {"count": 0, "url": ""},
                   "chaserAttempt": m.get("chaser") or {"count": 0, "url": ""}})
    return {"members": {"members": ms}}

def duel_ghost_url(gid):
    return "https://carxkun2.pythonanywhere.com/duels/ghost/" + str(gid)

def ghost_bytes(gid):
    try:
        import base64 as _b64
        g = (DUELS.get("ghosts") or {}).get(gid) or {}
        return _b64.b64decode(g.get("data") or "")
    except Exception:
        return b""

def _duel_find_member(race, owner):
    for m in (race.get("members") or []):
        if m.get("ownerId") == owner:
            return m
    return None

def _duel_ensure_member(slot, race):
    me = None
    for m in (slot.get("members") or []):
        if m.get("ownerId") == GUID:
            me = m; break
    if me is None:
        me = {"ownerId": GUID, "nickname": duel_nickname()}
        slot.setdefault("members", []).append(me)
    rm = _duel_find_member(race, GUID)
    if rm is None:
        rm = {"ownerId": GUID, "nickname": duel_nickname(),
              "leader": {"count": 0, "url": ""}, "chaser": {"count": 0, "url": ""}}
        race.setdefault("members", []).append(rm)
    return me, rm

_duels_load()

def async_champ_member():
    return {
        "ownerId": GUID,
        "ratingCurrent": 1000,
        "ratingReached": 1000,
        "splitUniqueId": "00000000-0000-0000-0000-000000000000",
        "splitStartCount": 0,
        "prizePlaces": {"places": [
            {"type": "FIRST", "count": 0},
            {"type": "SECOND", "count": 0},
            {"type": "THIRD", "count": 0},
        ]},
        "avgRatings": {"ratings": [
            {"type": "LEADER", "rating": 0.0, "count": 0.0},
            {"type": "CHASER", "rating": 0.0, "count": 0.0},
        ]},
    }

def async_champ_member_reported():
    return {
        "ownerId": GUID,
        "warnEnabled": False,
        "blockExpireDate": "0001-01-01T00:00:00",
        "blockEnabled": False,
        "receivedReports": {"reports": []},
    }

def find_league(lid):
    for l in (S.get("leagues") or []):
        if l.get("descriptionId") == lid: return l
    return None

def find_pass(lst, did):
    for p in (lst or []):
        if p.get("descriptionId") == did: return p
    return None

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def _send(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=UTF-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(b)
    def _read(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
            return self.rfile.read(n) if n > 0 else b""
        except Exception: return b""
    def do_GET(self): self.handle_req("GET")
    def do_POST(self): self.handle_req("POST")
    def do_PUT(self): self.handle_req("PUT")
    def do_DELETE(self): self.handle_req("DELETE")

    def handle_req(self, method):
        with _state_lock:
            return self._handle_req_locked(method)

    def _handle_req_locked(self, method):
        try:
            raw = self._read()
            path = self.path
            base = path.split("?")[0]
            q = urllib.parse.parse_qs(path.split("?")[1]) if "?" in path else {}
            ctype = (self.headers.get("Content-Type") or "")
            log("%s %s body=%s" % (method, path[:160], raw[:200].decode("utf-8", "replace").replace("\n", " ")))
            d = None
            authz = self.headers.get("Authorization") or ""
            log("  hdr auth=%s deviceId=%s appVersion=%s playerId=%s" % (authz[:30], (self.headers.get("deviceId") or "")[:20], self.headers.get("appVersion"), self.headers.get("playerId")))
            _tk = authz[7:] if authz.startswith("Bearer ") else authz
            _tk = _tk.replace("mock-refresh.", "").replace("mock.", "")
            if _tk and _tk.startswith("UserDEV") and _tk != CARXUSER:
                try: _use_state(_tk)
                except Exception: pass
            if base in ("/api/auth/token", "/api/auth/state"):
                d = {"carxId": CARXUSER, "username": "local@dr3", "verified": True,
                     "token": "mock." + CARXUSER, "refreshToken": "mock-refresh." + CARXUSER}
            elif base in ("/api/auth/login", "/api/auth/register"):
                email = ""; pwd = ""
                try:
                    if "form" in ctype or "urlencoded" in ctype:
                        f = urllib.parse.parse_qs(raw.decode("utf-8", "replace"))
                        email = (f.get("email") or f.get("username") or [""])[0]
                        pwd = (f.get("password") or [""])[0]
                    else:
                        j = json.loads(raw.decode("utf-8", "replace") or "{}")
                        email = j.get("email") or j.get("username") or ""
                        pwd = j.get("password") or ""
                except Exception: pass
                em = (email or "").strip().lower()
                acct = _accts.get(em) if em else None
                if acct and acct.get("pass") != _sha(pwd):
                    d = {"e": {"status": 401, "message": "wrong password"}}
                else:
                    if acct:
                        carxid = acct["carxId"]
                    elif em:
                        carxid = _new_account(em, pwd)
                    else:
                        carxid = CARXUSER
                    try: _use_state(carxid)
                    except Exception: pass
                    d = {"carxId": carxid, "username": email or "local@dr3", "token": "mock." + carxid,
                         "refreshToken": "mock-refresh." + carxid}
            elif base == "/api/player/login":
                d = {"login": True}
            elif base == "/api/player/auth":
                d = {"auth": True}
            elif base == "/api/player/getPlayerFat":
                d = {"player": fat()}
            elif base == "/api/player/league/getCampaign":
                d = {"chapters": S.get("leagueChapters") or [], "leagues": S.get("leagues") or []}
            elif base == "/api/player/league/getLeague":
                lid = (q.get("leagueDescriptionId") or [""])[0]
                d = {"league": find_league(lid) or {}}
            elif base == "/api/player/battlepass/getBattlePass":
                did = (q.get("descriptionId") or ["battle_pass_season_17"])[0]
                d = {"pass": find_pass(S.get("passes"), did) or {}}
            elif base == "/api/player/eventpass/getEventPass":
                did = (q.get("descriptionId") or ["event_jan_2027_frosty_gymkhana"])[0]
                d = {"pass": find_pass(S.get("eventPasses"), did) or {}}
            elif base == "/api/player/subscription/getCurrentSubscriptions":
                d = {"subscriptions": []}
            elif base == "/api/player/unlocked/vinyls/getUnlockedVinylsAndLiveries":
                d = {"unlockedVinyls": ((S.get("unlockedVinyls") or {}).get("data") or {}).get("vinyls") or [],
                     "unlockedLiveries": ((S.get("unlockedLiveries") or {}).get("data") or {}).get("liveries") or []}
            elif base == "/api/player/plastic/getPlastic":
                inv = [x for x in ((S.get("inventory") or {}).get("inventories") or []) if x.get("descriptionId") == "plastic"]
                d = {"plastic": {"inventories": inv, "inventoryNodes": [], "inventoryParts": []}}
            elif base == "/api/player/nickname/getNickname":
                d = {"nickname": (_extra_load("nick") or {}).get("nickname", "")}
            elif base == "/api/player/stand/getStandTimerStashMessages":
                d = {"messages": []}
            elif base == "/api/player/sponsors/getSponsorsContractTimerStashMessages":
                d = {"messages": []}
            elif base == "/api/player/sponsors/getSponsors":
                d = {"sponsors": P.get("sponsors") or {"slots": []}}
            elif base == "/api/player/news/getReadNews":
                d = {"news": []}
            elif base == "/api/player/settings/getSettings":
                d = {"settings": {}}
            elif base == "/api/player/statistics/setStatisticsByDescriptionId":
                did = (q.get("descriptionId") or [""])[0]
                try: bj = json.loads(raw.decode("utf-8", "replace") or "{}")
                except Exception: bj = {}
                data = bj.get("data") if isinstance(bj, dict) else None
                if isinstance(data, dict) and "data" not in data:
                    data = {"data": data}
                stats = S.get("statistics") or []
                if not isinstance(stats, list): stats = []
                hit = False
                for e in stats:
                    if e.get("descriptionId") == did:
                        if data is not None: e["data"] = data
                        e["version"] = int(e.get("version") or 0) + 1
                        hit = True; break
                if not hit and did:
                    stats.append({"ownerId": GUID, "descriptionId": did,
                                  "data": data if data is not None else {"data": {"value": ""}}, "version": 0})
                S["statistics"] = stats
                _save_state()
                d = {"diff": {}}
            elif base == "/api/player/adjustments/setAdjustments":
                try: bj = json.loads(raw.decode("utf-8", "replace") or "{}")
                except Exception: bj = {}
                adj = _extra_load("adjust")
                if isinstance(bj, dict): adj.update(bj)
                _extra_save("adjust", adj)
                d = {"diff": {}}
            elif base == "/api/player/adjustments/getAdjustments":
                d = {"adjustments": {}}
            elif base == "/api/player/settings/setSettings":
                try: bj = json.loads(raw.decode("utf-8", "replace") or "{}")
                except Exception: bj = {}
                st = _extra_load("settings")
                if isinstance(bj, dict):
                    inner = bj.get("settings") if isinstance(bj.get("settings"), dict) else bj
                    st.update(inner or {})
                _extra_save("settings", st)
                d = {"diff": {}}
            elif base in ("/api/player/selectCar", "/api/player/unselectCar"):
                uid = ""
                try:
                    dec = raw.decode("utf-8", "replace")
                    if "uniqueId" in dec:
                        if dec.lstrip().startswith("{"):
                            uid = json.loads(dec).get("uniqueId") or ""
                        else:
                            uid = (urllib.parse.parse_qs(dec).get("uniqueId") or [""])[0]
                except Exception: pass
                if base.endswith("unselectCar"): uid = ""
                if uid:
                    car = None
                    for c in (S.get("cars") or []):
                        if c.get("uniqueId") == uid: car = c; break
                    if car:
                        P.setdefault("state", {})["selectedCar"] = {"uniqueId": car["uniqueId"], "descriptionId": car.get("descriptionId")}
                        _save_state()
                d = {"diff": {}}
            elif base == "/api/player/statistics/getStatistics":
                d = {"statistics": S.get("statistics") or {}}
            elif base == "/api/player/statistics/getStatisticsByDescriptionId":
                d = {"statistics": S.get("statistics") or {}}
            elif base == "/api/player/getCustom":
                d = {"custom": P.get("custom") or {}}
            elif base == "/api/player/forceTimer":
                d = {"diff": {}}
            elif base in ("/api/player/inventory/getInventoryByDescriptionIds",
                          "/api/player/inventory/getInventoryByUniqueIds",
                          "/api/player/inventory/getInventoryNodesByTags",
                          "/api/player/inventory/getInventoryPartsByTags"):
                d = {"state": S.get("inventory") or {"inventories": [], "inventoryNodes": [], "inventoryParts": []}}
            elif base == "/api/player/livery/slot/getLiverySlots":
                d = {"slots": S.get("liverySlots") or []}
            elif base == "/api/player/livery/slot/getLiverySlotsByCarDescriptionIds":
                by_car = {}
                for slot in (S.get("liverySlots") or []):
                    by_car.setdefault(slot.get("carDescriptionId") or "", []).append(slot)
                d = {"slots": by_car}
            elif base == "/api/player/livery/slot/getLiverySlotsHashes":
                d = {"slots": livery_hashes(S.get("liverySlots") or [])}
            elif base == "/api/player/livery/slot/getLiverySlotsHashesByCarDescriptionIds":
                by_car = {}
                for slot in (S.get("liverySlots") or []):
                    by_car.setdefault(slot.get("carDescriptionId") or "", []).append(slot)
                d = {"slots": {car: livery_hashes(slots) for car, slots in by_car.items()}}
            elif base in ("/api/marketplace/getSlotsWithLots", "/api/marketplace/getSlotsByCategory", "/api/marketplace/getSlots"):
                d = {"slots": [], "lots": []}
            elif base == "/api/marketplace/offer/getOffers":
                d = {"searchOffers": [], "searchOffersExpireDate": "2027-12-13T16:51:21.541114",
                     "searchOffersLastDate": "2026-12-13T16:40:34.133516"}
            elif base == "/api/marketplace/bought/getLotBoughts":
                d = {"boughts": []}
            elif base == "/api/marketplace/bought/getLotBought":
                d = {"bought": {}}
            elif base == "/api/marketplace/offer/getOfferContentCar":
                d = {"lot": {}, "car": {}}
            elif base == "/api/marketplace/getSlotContentCar":
                d = {"lot": {}, "car": {}}
            elif base == "/api/marketplace/offer/getOfferRatio":
                d = {"ratio": 0}
            elif base == "/api/marketplace/like/getMemberLike":
                d = {"like": []}
            elif base == "/api/marketplace/member/getMemberShelf":
                d = {"shelf": []}
            elif base == "/api/marketplace/member/getMemberSuspend":
                d = {"suspend": {}}
            elif base == "/api/marketplace/moderation/getLotStashes":
                d = {"stashes": []}
            elif base == "/api/marketplace/name/getMemberNames":
                d = {"names": []}
            elif base == "/api/marketplace/setup/getSetup":
                d = {"setup": {"enabled": True, "costSellBoundaryMin": 50, "costSellBoundaryMax": 2000, "costSellFee": 30, "costFastSellBoundary": 50, "costFastSellFee": 30, "searchOffersSize": 10, "searchOffersPoolSize": 80, "searchOffersDuration": 600, "searchOffersCooldown": 20, "searchOffersAlive": 1209600, "likedExpiredPeriod": 259200, "lookupSize": 20, "lookupCooldown": 2, "liveryInactiveEnabled": True, "liveryInactivePeriod": 2592000}}
            elif base == "/api/freeride/activity/config/getConfigAccesses":
                d = {"accesses": []}
            elif base == "/api/freeride/activity/primary/getPrimaryActivities":
                d = {"activities": []}
            elif base == "/api/freeride/activity/getActivitiesBestScores":
                d = {"scores": []}
            elif base == "/api/freeride/activity/primary/getPrimaryActivityLocationsRewards":
                d = {"locationsRewards": []}
            elif base == "/api/freeride/activity/primary/getPrimaryActivityWorldRewards":
                d = {"worldRewards": {}}
            elif base == "/api/freeride/getMember":
                d = {"member": {"state": {"state": {}}, "ownerId": GUID,
                                "raceUniqueId": "00000000-0000-0000-0000-000000000000"}}
            elif base in ("/api/freeride/getConfigContent", "/api/freeride/activity/config/getConfigContent"):
                d = {"content": "{}"}
            elif base == "/api/freeride/activity/primary/getPrimaryActivity":
                did = (q.get("descriptionId") or [""])[0]
                d = {"activity": {"completed": False, "ownerId": GUID, "tasks": [], "descriptionId": did}}
            elif base == "/api/freeride/getRace":
                d = {"race": None}
            elif base in ("/api/freeride/startRace", "/api/freeride/pushRaceWithTiresAndEventsWithSign",
                          "/api/freeride/finishRaceWithTiresAndEventsWithSign"):
                d = {"race": {"startDate": "0001-01-01T00:00:00", "finishDate": "0001-01-01T00:00:00",
                              "state": {"state": {}}, "configDescriptionId": "",
                              "uniqueId": "00000000-0000-0000-0000-000000000000"},
                     "reward": {"resources": [], "inventories": [], "cars": [], "reputations": [],
                                "unlockedFeatures": [], "upgradedFeatures": [], "unlockedVinyls": [],
                                "unlockedLiveries": [], "receivedContainers": [], "timers": [],
                                "volumeCars": [], "attachments": []}}
            elif base in ("/api/freeride/activity/primary/receivePrimaryActivityRewards",
                          "/api/freeride/activity/primary/receivePrimaryActivityLocationReward",
                          "/api/freeride/activity/primary/receivePrimaryActivityWorldReward"):
                zeros = {"soft": 0, "hard": 0, "fans": 0, "fuel": 0, "campaignCardFreeTry": 0}
                zd = {"resource": {"adds": zeros, "removes": zeros, "updates": zeros},
                      "inventory": {"adds": [], "removes": [], "updates": []},
                      "car": {"adds": [], "removes": [], "updates": []},
                      "reputation": {"adds": [], "removes": [], "updates": []}}
                if base.endswith("LocationReward"):
                    d = {"locationRewards": {"receivedRewards": [], "descriptionId": "", "ownerId": GUID},
                         "rewards": [], "diff": zd}
                elif base.endswith("WorldReward"):
                    d = {"worldRewards": {"receivedRewards": [], "ownerId": GUID}, "rewards": [], "diff": zd}
                else:
                    d = {"activity": {"completed": True, "ownerId": GUID, "tasks": [], "descriptionId": ""},
                         "rewards": [], "diff": zd}
            elif base == "/api/freeride/activity/primary/pushPrimaryActivityGhost":
                d = {"ghost": {"ownerId": GUID, "descriptionId": "", "ghost": {}}}
            elif base == "/api/freeride/activity/primary/pullPrimaryActivityGhost":
                d = {"url": ""}
            elif base in ("/api/freeride/activity/pushActivityBestScores", "/api/freeride/activity/getActivityBestScores"):
                d = {"scores": {"ownerId": GUID, "scores": [], "descriptionId": ""}}
            elif base == "/api/car/getPlayerCar":
                uid = ""
                try:
                    if "uniqueId" in raw.decode("utf-8", "replace"):
                        f = urllib.parse.parse_qs(raw.decode("utf-8", "replace"))
                        uid = (f.get("uniqueId") or [""])[0]
                    if not uid and "uniqueId" in q:
                        uid = (q.get("uniqueId") or [""])[0]
                except Exception: pass
                car = None
                for c in (S.get("cars") or []):
                    if c.get("uniqueId") == uid: car = c; break
                if car is None and (S.get("cars") or []): car = S["cars"][0]
                d = {"car": {"uniqueId": car.get("uniqueId"), "descriptionId": car.get("descriptionId"),
                             "inventoryState": car.get("inventoryState") or {}, "visualData": car.get("visualData") or ""}} if car else {}
            elif base == "/api/car/getPlayerCars":
                d = {"cars": [{"uniqueId": c.get("uniqueId"), "descriptionId": c.get("descriptionId"),
                               "inventoryState": c.get("inventoryState") or {}, "visualData": c.get("visualData") or ""} for c in (S.get("cars") or [])]}
            elif base in ("/api/player/getStands", "/api/player/stand/getStands"):
                d = {"stands": S.get("stands") or []}
            elif base in ("/api/gcs/geo/getCountry",):
                d = {"country": "China", "countryCode": "CN"}
            elif base == "/api/player/livery/slot/getUnlockedLiverySlots":
                d = {"slots": unlocked_livery_slots()}
            elif base.startswith("/api/duels/"):
                action = base[len("/api/duels/"):]
                if action.startswith("race/"):
                    action = action[5:]
                bj = _bodyjson(raw)
                member = duel_member()
                zeros = {"soft": 0, "hard": 0, "fans": 0, "fuel": 0, "campaignCardFreeTry": 0}
                zero = {"resource": {"adds": zeros, "removes": zeros, "updates": zeros},
                        "inventory": {"adds": [], "removes": [], "updates": []},
                        "car": {"adds": [], "removes": [], "updates": []},
                        "reputation": {"adds": [], "removes": [], "updates": []}}
                if action == "getMember":
                    d = {"member": member}
                elif action == "getRandomSlotQueue":
                    d = {"queue": 0, "member": member}
                elif action == "getRandomSlotRate":
                    d = {"rate": 0}
                elif action == "extendAvailableSlots":
                    d = {"member": member, "diff": zero}
                elif action in ("createInviteSlot", "createRandomSlot"):
                    sid = str(uuid.uuid4())
                    s = {"uniqueId": sid, "kind": ("invite" if action == "createInviteSlot" else "random"),
                         "owner": GUID, "ownerNickname": duel_nickname(),
                         "opponent": bj.get("opponent") or "",
                         "members": [{"ownerId": GUID, "nickname": duel_nickname()}],
                         "raceIds": [], "raceUniqueId": "00000000-0000-0000-0000-000000000000", "created": _now_iso()}
                    DUELS["slots"][sid] = s
                    _duels_save()
                    d = {"member": member, "slot": duel_slot_api(s), "slotMeta": duel_meta_api(s)}
                elif action in ("getInviteSlotsWithRaces", "getRandomSlotsWithRaces"):
                    kind = "invite" if "Invite" in action else "random"
                    slots = [x for x in (DUELS.get("slots") or {}).values() if x.get("kind") == kind]
                    races = []
                    for x in slots:
                        for rid in (x.get("raceIds") or []):
                            r = (DUELS.get("races") or {}).get(rid)
                            if r: races.append(duel_race_api(r))
                    d = {"member": member,
                         "slots": [duel_slot_api(x) for x in slots],
                         "slotsMeta": [duel_meta_api(x) for x in slots],
                         "races": races}
                elif action in ("getInviteSlotRaces", "getRandomSlotRaces"):
                    kind = "invite" if "Invite" in action else "random"
                    races = []
                    for x in (DUELS.get("slots") or {}).values():
                        if x.get("kind") != kind: continue
                        for rid in (x.get("raceIds") or []):
                            r = (DUELS.get("races") or {}).get(rid)
                            if r: races.append(duel_race_api(r))
                    d = {"member": member, "races": races}
                elif action == "createRace":
                    sid = bj.get("slotUniqueId") or ""
                    slot = (DUELS.get("slots") or {}).get(sid)
                    if slot is None:
                        d = {"e": {"status": 404, "message": "slot not found"}}
                    else:
                        rid = str(uuid.uuid4())
                        owner = slot.get("owner") or (slot.get("members") or [{}])[0].get("ownerId")
                        race = {"uniqueId": rid, "slotId": sid, "created": _now_iso(),
                                "members": [{"ownerId": owner, "nickname": slot.get("ownerNickname") or "",
                                             "leader": {"count": 0, "url": ""}, "chaser": {"count": 0, "url": ""}}]}
                        me, rm = _duel_ensure_member(slot, race)
                        slot.setdefault("raceIds", []).append(rid)
                        slot["raceUniqueId"] = rid
                        DUELS["races"][rid] = race
                        _duels_save()
                        d = {"member": member, "slot": duel_slot_api(slot), "slotMeta": duel_meta_api(slot),
                             "race": duel_race_api(race), "rewards": [], "diff": zero}
                elif action in ("startRace", "getInviteSlotWithRace", "getRandomSlotWithRace"):
                    sid = bj.get("slotUniqueId") or (q.get("slotUniqueId") or [""])[0]
                    rid = bj.get("raceUniqueId") or (q.get("raceUniqueId") or [""])[0]
                    slot = (DUELS.get("slots") or {}).get(sid)
                    race = (DUELS.get("races") or {}).get(rid) if rid else None
                    if slot is None or race is None:
                        d = {"e": {"status": 404, "message": "slot/race not found"}}
                    else:
                        me, rm = _duel_ensure_member(slot, race)
                        _duels_save()
                        d = {"member": member, "slot": duel_slot_api(slot), "slotMeta": duel_meta_api(slot),
                             "race": duel_race_api(race), "rewards": [], "diff": zero}
                elif action == "finishRace":
                    sid = bj.get("slotUniqueId") or ""
                    rid = bj.get("raceUniqueId") or ""
                    slot = (DUELS.get("slots") or {}).get(sid)
                    race = (DUELS.get("races") or {}).get(rid)
                    if slot is None or race is None:
                        d = {"e": {"status": 404, "message": "slot/race not found"}}
                    else:
                        me, rm = _duel_ensure_member(slot, race)
                        src = bj.get("source") or {}
                        rt = str(src.get("raceType") or "").lower()
                        gdata = None
                        gs = src.get("raceGhostSource")
                        if isinstance(gs, dict):
                            gdata = gs.get("data")
                        gid = str(uuid.uuid4())
                        if gdata:
                            DUELS["ghosts"][gid] = {"data": gdata, "slot": sid, "race": rid, "owner": GUID, "created": _now_iso()}
                            url = duel_ghost_url(gid)
                        else:
                            url = ""
                        att = rm.get("chaser" if ("chaser" in rt or "shadow" in rt) else "leader") or {"count": 0, "url": ""}
                        att = {"count": int(att.get("count") or 0) + 1, "url": url}
                        rm["chaser" if ("chaser" in rt or "shadow" in rt) else "leader"] = att
                        rs = S.setdefault("resources", {})
                        rs["soft"] = int(rs.get("soft") or 0) + 300
                        add = {"soft": 300, "hard": 0, "fans": 0, "fuel": 0, "campaignCardFreeTry": 0}
                        diff = {"resource": {"adds": add, "removes": zeros, "updates": zeros},
                                "inventory": {"adds": [], "removes": [], "updates": []},
                                "car": {"adds": [], "removes": [], "updates": []},
                                "reputation": {"adds": [], "removes": [], "updates": []}}
                        _save_state()
                        _duels_save()
                        d = {"member": member, "slot": duel_slot_api(slot), "slotMeta": duel_meta_api(slot),
                             "race": duel_race_api(race), "rewards": [], "diff": diff}
                elif action == "receiveRaceReward":
                    rs = S.setdefault("resources", {})
                    rs["soft"] = int(rs.get("soft") or 0) + 100
                    add = {"soft": 100, "hard": 0, "fans": 0, "fuel": 0, "campaignCardFreeTry": 0}
                    diff = {"resource": {"adds": add, "removes": zeros, "updates": zeros},
                            "inventory": {"adds": [], "removes": [], "updates": []},
                            "car": {"adds": [], "removes": [], "updates": []},
                            "reputation": {"adds": [], "removes": [], "updates": []}}
                    _save_state()
                    d = {"member": member, "rewards": [], "diff": diff}
                elif action in ("removeInviteSlot", "removeRandomSlot", "cancelRandomSlot"):
                    sid = bj.get("uniqueId") or bj.get("slotUniqueId") or ""
                    if sid and sid in (DUELS.get("slots") or {}):
                        DUELS["slots"].pop(sid, None)
                        _duels_save()
                    d = {"member": member}
                else:
                    d = duels_state()
            elif base == "/api/asyncchamp/getMember":
                d = {"member": async_champ_member()}
            elif base == "/api/asyncchamp/entry/getEntries":
                d = {"entries": []}
            elif base == "/api/asyncchamp/reports/getMemberReported":
                d = {"reported": async_champ_member_reported()}
            elif base in ("/api/player/league/startLeagueQuestExt", "/api/player/league/finishLeagueQuestExt"):
                bj = _bodyjson(raw)
                lid = bj.get("leagueDescriptionId") or (q.get("leagueDescriptionId") or [""])[0]
                qid = bj.get("leagueQuestDescriptionId") or (q.get("leagueQuestDescriptionId") or [""])[0]
                lg = find_league(lid)
                if lg is not None and qid:
                    qs = (lg.setdefault("quests", {}) or {}).setdefault("quests", []) or []
                    if not isinstance(qs, list): qs = []
                    qt = None
                    for x in qs:
                        if x.get("descriptionId") == qid: qt = x; break
                    if qt is None:
                        qt = {"descriptionId": qid, "completedGoals": 0, "adCard": False, "paidCards": 0,
                              "completed": False, "startDate": _now_iso(), "finishDate": "0001-01-01T00:00:00"}
                        qs.append(qt)
                    lg["quests"] = {"quests": qs}
                    if base.endswith("finishLeagueQuestExt"):
                        qt["completed"] = True
                        qt["completedGoals"] = int(bj.get("completedGoals") or 3)
                        qt["finishDate"] = _now_iso()
                        if qs and all(x.get("completed") for x in qs):
                            lg["completed"] = True
                    _save_state()
                d = {"diff": {}}
            elif base == "/api/player/league/receiveLeagueReward":
                bj = _bodyjson(raw)
                lid = bj.get("leagueDescriptionId") or (q.get("leagueDescriptionId") or [""])[0]
                lg = find_league(lid)
                if lg is not None:
                    lg["rewardReceived"] = True
                    _save_state()
                d = {"diff": {}}
            elif base in ("/api/player/battlepass/applyBattlePassEvents", "/api/player/eventpass/applyEventPassEvents"):
                bj = _bodyjson(raw)
                did = bj.get("descriptionId") or (q.get("descriptionId") or [""])[0] or ("battle_pass_season_17" if "battlepass" in base else "event_jan_2027_frosty_gymkhana")
                pts = 0
                for ev in (bj.get("eventData") or []):
                    if isinstance(ev, dict):
                        for k in ("points", "value", "amount"):
                            v = ev.get(k)
                            if isinstance(v, (int, float)): pts += int(v); break
                lst = S.get("passes") if "battlepass" in base else S.get("eventPasses")
                pz = find_pass(lst, did)
                if pz is not None and pts:
                    pz["points"] = int(pz.get("points") or 0) + pts
                    _save_state()
                d = {"diff": {}}
            elif base == "/api/car/applyPlayerCarTires":
                bj = _bodyjson(raw)
                uid = bj.get("uniqueId") or (q.get("uniqueId") or [""])[0]
                tstate = bj.get("tyresInventoryState")
                for c in (S.get("cars") or []):
                    if c.get("uniqueId") == uid and isinstance(tstate, dict):
                        c["inventoryState"] = tstate
                        _save_state()
                        break
                d = {"diff": {}}
            elif base == "/api/car/inventory/applyPlayerCarStatsInventory":
                bj = _bodyjson(raw)
                uid = bj.get("uniqueId") or (q.get("uniqueId") or [""])[0]
                chs = bj.get("inventoriesToChange") or []
                for c in (S.get("cars") or []):
                    if c.get("uniqueId") == uid:
                        parts = ((c.get("inventoryState") or {}).get("inventoryParts") or [])
                        for ch in chs:
                            if not isinstance(ch, dict): continue
                            for pt in parts:
                                if pt.get("uniqueId") == ch.get("uniqueId") or (ch.get("descriptionId") and pt.get("descriptionId") == ch.get("descriptionId")):
                                    if isinstance(ch.get("stats"), dict): pt["stats"] = ch["stats"]
                        _save_state()
                        break
                d = {"diff": {}}
            elif base == "/api/player/race/finishRace":
                bj = _bodyjson(raw)
                cf = bj.get("carFat")
                if isinstance(cf, dict) and cf.get("uniqueId"):
                    for c in (S.get("cars") or []):
                        if c.get("uniqueId") == cf.get("uniqueId"):
                            if isinstance(cf.get("inventoryState"), dict): c["inventoryState"] = cf["inventoryState"]
                            if cf.get("visualData"): c["visualData"] = cf["visualData"]
                            break
                rs = P.setdefault("resources", {})
                soft, fans = 500, 5
                rs["soft"] = int(rs.get("soft") or 0) + soft
                rs["fans"] = int(rs.get("fans") or 0) + fans
                _save_state()
                adds = {"soft": soft, "hard": 0, "fans": fans, "fuel": 0, "campaignCardFreeTry": 0}
                zeros = {"soft": 0, "hard": 0, "fans": 0, "fuel": 0, "campaignCardFreeTry": 0}
                d = {"reward": {"resources": [adds]},
                     "diff": {"resource": {"adds": adds, "removes": zeros, "updates": zeros},
                              "inventory": {"adds": [], "removes": [], "updates": []},
                              "car": {"adds": [], "removes": [], "updates": []},
                              "reputation": {"adds": [], "removes": [], "updates": []}}}
            elif base == "/api/player/setCustom":
                bj = _bodyjson(raw)
                if isinstance(bj, dict) and bj:
                    P["custom"] = bj
                    _save_state()
                d = {"diff": {}}
            elif base == "/api/player/nickname/changeNickname":
                nk = ""
                try:
                    dec = raw.decode("utf-8", "replace").strip()
                    if dec.startswith("{"):
                        nk = _bodyjson(raw).get("nickname") or ""
                    else:
                        nk = (urllib.parse.parse_qs(dec).get("nickname") or [dec.strip('"')])[0]
                except Exception: pass
                if nk: _extra_save("nick", {"nickname": nk})
                d = {"diff": {}}
            elif base in ("/api/player/livery/slot/fillLiverySlot", "/api/player/livery/slot/clearLiverySlot"):
                bj = _bodyjson(raw)
                did = bj.get("descriptionId") or (q.get("descriptionId") or [""])[0]
                cid = bj.get("carDescriptionId") or ""
                slots = S.get("liverySlots") or []
                hit = None
                for sl in slots:
                    if did and sl.get("descriptionId") == did: hit = sl; break
                    if not did and cid and sl.get("carDescriptionId") == cid: hit = sl; break
                if hit is None and cid:
                    hit = {"ownerId": GUID, "descriptionId": did or ("livery_slot_%d" % (len(slots) + 1)),
                           "carDescriptionId": cid, "liveryData": "", "liveryState": {}}
                    slots.append(hit); S["liverySlots"] = slots
                if hit is not None:
                    if base.endswith("clearLiverySlot"):
                        hit["liveryData"] = ""; hit["liveryState"] = {}
                    else:
                        if bj.get("liveryData") is not None: hit["liveryData"] = bj["liveryData"]
                        if isinstance(bj.get("liveryState"), dict): hit["liveryState"] = bj["liveryState"]
                        if bj.get("carDescriptionId"): hit["carDescriptionId"] = bj["carDescriptionId"]
                    _save_state()
                d = {"diff": {}}
            elif base == "/api/player/shop/upgrade/buyUpgradeFeature":
                bj = _bodyjson(raw)
                fid = bj.get("featureId") or bj.get("descriptionId") or (q.get("featureId") or [""])[0]
                if fid:
                    uf = P.setdefault("upgradedFeatures", {}).setdefault("features", [])
                    if isinstance(uf, list) and not any(isinstance(x, dict) and x.get("featureId") == fid for x in uf):
                        uf.append({"featureId": fid, "featureType": bj.get("featureType") or ""})
                        _save_state()
                d = {"diff": {}}
            elif base in ("/api/car/repair/repairPlayerCarAll", "/api/car/repair/repairPlayerCarBody", "/api/car/repair/repairPlayerCarNodes"):
                d = {"diff": {}}
            elif base == "/api/player/shop/buyShopInternalProduct":
                bj = _bodyjson(raw)
                pid = bj.get("productId") or (q.get("productId") or [""])[0]
                if pid:
                    bp = P.setdefault("boughtProducts", {}).setdefault("products", {})
                    bp[pid] = int(bp.get(pid) or 0) + 1
                    _save_state()
                d = {"diff": {}}
            elif base in GEN:
                k, v = GEN[base]
                if base == "/api/player/livery/slot/getLiverySlot": v = {}
                if base == "/api/player/container/getReceivedContainers": v = P.get("receivedContainers") or {"containers": []}
                if base == "/api/player/top32/fake/getChampionships": v = S.get("championships") or []
                if k == "diff" and "receive" in base:
                    rs = P.setdefault("resources", {})
                    adds = {"soft": 200, "hard": 0, "fans": 2, "fuel": 0, "campaignCardFreeTry": 0}
                    for kk, vv in adds.items():
                        if vv: rs[kk] = int(rs.get(kk) or 0) + vv
                    zeros = {"soft": 0, "hard": 0, "fans": 0, "fuel": 0, "campaignCardFreeTry": 0}
                    v = {"resource": {"adds": adds, "removes": zeros, "updates": zeros},
                         "inventory": {"adds": [], "removes": [], "updates": []},
                         "car": {"adds": [], "removes": [], "updates": []},
                         "reputation": {"adds": [], "removes": [], "updates": []}}
                    _save_state()
                d = {k: v}
            else:
                d = {}
            try:
                if base in GEN and isinstance(GEN.get(base), tuple) and GEN[base][0] == "diff":
                    _save_state()
            except Exception: pass
            self._send({"d": d, "t": {"t": now()}})
        except Exception as e:
            log("ERR " + repr(e))
            try: self._send({"e": {"m": "private server error"}, "t": {"t": now()}}, 500)
            except Exception: pass

if __name__ == "__main__":
    HOST = os.environ.get("DR3PRIV_HOST") or ("0.0.0.0" if os.environ.get("PORT") else "127.0.0.1")
    srv = ThreadingHTTPServer((HOST, PORT), H)
    log("DR3 private server on %s:%d state=%s carxUser=%s cars=%d" % (HOST, PORT, STATE_FILE, CARXUSER, len(S.get("cars") or [])))
    srv.serve_forever()
