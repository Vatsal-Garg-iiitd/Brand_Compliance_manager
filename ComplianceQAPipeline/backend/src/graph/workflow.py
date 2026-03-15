from langgraph.graph import StateGraph, END
from backend.src.graph.state import videoAuditState
from backend.src.graph.nodes import (audio_content_node,index_video_node)

def create_graph():
     workflow=StateGraph(videoAuditState)
     workflow.add_node("indexer",index_video_node)
     workflow.add_node("auditor",audio_content_node)
     workflow.set_entry_point("indexer")

     workflow.add_edge("indexer","auditor")
     workflow.add_edge("auditor",END)

     app=workflow.compile()
     return app

app=create_graph()