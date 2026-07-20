"""
Cypher Queries for Batch Ingestion using UNWIND.
This optimizes writing thousands of Slack nodes & edges per transaction.
Explicitly stores all Channels, DMs, Group DMs, and Huddles as :Room nodes.
"""

UPSERT_WORKSPACE = """
UNWIND $workspaces AS ws
MERGE (w:Workspace {id: ws.id})
SET w.name = ws.name,
    w.domain = ws.domain,
    w.email_domain = ws.email_domain,
    w.updated_at = timestamp()
"""

UPSERT_USERS = """
UNWIND $users AS u
MERGE (usr:User {id: u.id})
SET usr.name = u.name,
    usr.real_name = u.real_name,
    usr.email = u.email,
    usr.title = u.title,
    usr.is_bot = u.is_bot,
    usr.is_admin = u.is_admin,
    usr.tz = u.tz,
    usr.updated_at = timestamp()

WITH usr, u
MATCH (w:Workspace {id: u.team_id})
MERGE (usr)-[:BELONGS_TO]->(w)
"""

UPSERT_USERGROUPS = """
UNWIND $usergroups AS ug
MERGE (g:UserGroup {id: ug.id})
SET g.name = ug.name,
    g.handle = ug.handle,
    g.description = ug.description

WITH g, ug
MATCH (w:Workspace {id: ug.team_id})
MERGE (g)-[:CONTAINED_IN]->(w)
"""

UPSERT_ROOMS = """
UNWIND $rooms AS rm
MERGE (r:Room {id: rm.id})
SET r.name = rm.name,
    r.room_type = rm.room_type,
    r.is_private = rm.is_private,
    r.is_archived = rm.is_archived,
    r.topic = rm.topic,
    r.purpose = rm.purpose,
    r.created = rm.created,
    r.num_members = rm.num_members,
    r.updated_at = timestamp()

// Add secondary labels dynamically for easy filtering (e.g. :Channel, :DirectMessage)
WITH r, rm
CALL apoc.create.addLabels(r, [rm.label_type]) YIELD node

WITH r, rm
MATCH (w:Workspace {id: rm.team_id})
MERGE (r)-[:BELONGS_TO]->(w)
"""

# Simple fallback Cypher query if APOC is not installed
UPSERT_ROOMS_SIMPLE = """
UNWIND $rooms AS rm
MERGE (r:Room {id: rm.id})
SET r.name = rm.name,
    r.room_type = rm.room_type,
    r.is_private = rm.is_private,
    r.is_archived = rm.is_archived,
    r.topic = rm.topic,
    r.purpose = rm.purpose,
    r.created = rm.created,
    r.updated_at = timestamp()

WITH r, rm
MATCH (w:Workspace {id: rm.team_id})
MERGE (r)-[:BELONGS_TO]->(w)
"""

UPSERT_ROOM_MEMBERSHIPS = """
UNWIND $memberships AS m
MATCH (u:User {id: m.user_id})
MATCH (r:Room {id: m.room_id})
MERGE (u)-[rel:MEMBER_OF]->(r)
SET rel.updated_at = timestamp()
"""

UPSERT_MESSAGES = """
UNWIND $messages AS m
MERGE (msg:Message {id: m.id})
SET msg.ts = m.ts,
    msg.text = m.text,
    msg.thread_ts = m.thread_ts,
    msg.reply_count = m.reply_count,
    msg.type = m.type,
    msg.updated_at = timestamp()

WITH msg, m
MATCH (r:Room {id: m.room_id})
MERGE (msg)-[:POSTED_IN]->(r)

WITH msg, m
WHERE m.user_id IS NOT NULL
MATCH (u:User {id: m.user_id})
MERGE (u)-[:POSTED]->(msg)
"""

UPSERT_THREAD_RELATIONSHIPS = """
UNWIND $threads AS t
MATCH (reply:Message {id: t.reply_id})
MATCH (parent:Message {id: t.parent_id})
MERGE (reply)-[:REPLIED_TO]->(parent)
"""

UPSERT_REACTIONS = """
UNWIND $reactions AS r
MATCH (u:User {id: r.user_id})
MATCH (m:Message {id: r.message_id})
MERGE (u)-[rx:REACTED_TO]->(m)
SET rx.emoji = r.emoji
"""

UPSERT_MENTIONS = """
UNWIND $mentions AS men
MATCH (m:Message {id: men.message_id})
MATCH (u:User {id: men.mentioned_user_id})
MERGE (m)-[:MENTIONS]->(u)
"""
