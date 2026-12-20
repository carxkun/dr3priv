#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DR3 本地私服（mock）—— 监听 127.0.0.1:8899
数据源: DR3PRIV_STATE (默认 /tmp/dr3_state_862.json)
"""
import json, os, sys, time, threading, datetime, urllib.parse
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
            if base in ("/api/auth/token", "/api/auth/state"):
                d = {"carxId": CARXUSER, "username": "local@dr3", "verified": True,
                     "token": "mock." + CARXUSER, "refreshToken": "mock-refresh." + CARXUSER}
            elif base in ("/api/auth/login", "/api/auth/register"):
                email = ""
                try:
                    if "form" in ctype or "urlencoded" in ctype:
                        f = urllib.parse.parse_qs(raw.decode("utf-8", "replace"))
                        email = (f.get("email") or f.get("username") or [""])[0]
                    else:
                        j = json.loads(raw.decode("utf-8", "replace") or "{}")
                        email = j.get("email") or j.get("username") or ""
                except Exception: pass
                d = {"carxId": CARXUSER, "username": email or "local@dr3", "token": "mock." + CARXUSER,
                     "refreshToken": "mock-refresh." + CARXUSER}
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
                d = {"nickname": ""}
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
            elif base in ("/api/duels/getInviteSlotsWithRaces",
                          "/api/duels/getRandomSlotsWithRaces"):
                d = duels_state()
            elif base == "/api/asyncchamp/getMember":
                d = {"member": async_champ_member()}
            elif base == "/api/asyncchamp/entry/getEntries":
                d = {"entries": []}
            elif base == "/api/asyncchamp/reports/getMemberReported":
                d = {"reported": async_champ_member_reported()}
            elif base in GEN:
                k, v = GEN[base]
                if base == "/api/player/livery/slot/getLiverySlot": v = {}
                if base == "/api/player/container/getReceivedContainers": v = P.get("receivedContainers") or {"containers": []}
                if base == "/api/player/top32/fake/getChampionships": v = S.get("championships") or []
                d = {k: v}
            else:
                d = {}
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
