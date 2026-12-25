"""Temporary: can Buffer read the comments of each platform? Reads only, prints counts, no comment texts."""
import post as P
T = "query T($n: String!) { __type(name: $n) { fields { name type { name kind ofType { name kind ofType { name kind ofType { name } } } } } inputFields { name type { name kind ofType { name kind ofType { name } } } } enumValues { name } } }"
def nm(t):
    while t and not t.get("name"): t = t.get("ofType")
    return (t or {}).get("name")
for n in ("EngagementType", "ReplyToEngagementInput", "EngagementFilters", "EngagementStatus", "EngagementSortInput"):
    t = P.gql(T, n=n)["__type"] or {}
    print("SCHEMA", n, "|", ", ".join(f["name"] + ":" + f["type"]["kind"] + ":" + str(nm(f["type"])) for f in (t.get("fields") or t.get("inputFields") or [])), ",".join(e["name"] for e in t.get("enumValues") or []))
kinds = [e["name"] for e in P.gql(T, n="EngagementType")["__type"]["enumValues"]]
good, bad = P.channels(P.load(P.STATE)["youtube"])
Q = "query C($i: EngagementInboxByChannelIdsInput!) { engagementInboxByChannelIds(first: 50, input: $i) { edges { node { __typename ... on Engagement { id status isOwnEngagement repliedAt publishedAt } } } } }"
for s, c in good.items():
    for k in kinds:
        try:
            e = P.gql(Q, i={"organizationId": c["org"], "channelIds": [c["id"]], "engagementType": k})["engagementInboxByChannelIds"]["edges"]
            print("COMMENTS", s, k, len(e), [(x["node"].get("status"), x["node"].get("isOwnEngagement"), x["node"].get("publishedAt")) for x in e])
        except Exception as x: print("COMMENTS", s, k, type(x).__name__, str(x)[-500:])
