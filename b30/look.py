"""Temporary: looks which comment tools the Buffer API has. Reads only."""
import post as P
T = "query T($n: String!) { __type(name: $n) { fields { name args { name type { name kind ofType { name } } } type { name kind ofType { name kind ofType { name } } } } inputFields { name type { name kind ofType { name kind ofType { name } } } } enumValues { name } possibleTypes { name } } }"
def nm(t):
    while t and not t.get("name"): t = t.get("ofType")
    return (t or {}).get("name")
def show(n):
    t = P.gql(T, n=n)["__type"]
    if t: print("SCHEMA", n, "|", ", ".join(f["name"] + ":" + str(nm(f["type"])) for f in (t["fields"] or t["inputFields"] or [])), ",".join(e["name"] for e in t["enumValues"] or []), ",".join(e["name"] for e in t["possibleTypes"] or []))
r = P.gql("{ __schema { mutationType { name fields { name args { name type { name kind ofType { name } } } } } } }")["__schema"]["mutationType"]
print("SCHEMA mutations |", ", ".join(f["name"] + "(" + ",".join(str(nm(a["type"])) for a in f["args"]) + ")" for f in r["fields"]))
q = {f["name"]: f for f in P.gql(T, n="Query")["__type"]["fields"]}
for n in q:
    if "ngagement" in n:
        for a in q[n]["args"]:
            if nm(a["type"]) not in ("Int", "String"): show(nm(a["type"]))
for n in ("Engagement", "EngagementConversation", "EngagementConversationsResponse", "EngagementCountsByChannelIdsResponse", "EngagementInboxByChannelIdsConnection"): show(n)
good, bad = P.channels(P.load(P.STATE)["youtube"])
for s, c in good.items():
    try: print("COUNTS", s, P.gql("query C($i: EngagementCountsByChannelIdsInput!) { engagementCountsByChannelIds(input: $i) { __typename } }", i={"organizationId": c["org"], "channelIds": [c["id"]]}))
    except Exception as e: print("COUNTS", s, type(e).__name__, str(e)[:400])
