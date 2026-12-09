
# knowledge_base/knowledge_graph.py

import networkx as nx
import matplotlib.pyplot as plt

from knowledge_base.facts import students, rooms

G = nx.DiGraph()

# Add student nodes and relationships
for student in students:
    name = student["name"]

    G.add_node(name, category="Student")

    G.add_edge(name, student["preferred_room"],
               relation="Prefers")

    G.add_edge(name, student["gender"],
               relation="Gender")

# Add room nodes and relationships
for room in rooms:
    room_name = f"Room {room['room_id']}"

    G.add_node(room_name, category="Room")

    G.add_edge(room_name, room["room_type"],
               relation="Type")

    G.add_edge(room_name,
               "AC" if room["has_ac"] else "Non-AC",
               relation="Facility")

    G.add_edge(room_name, f"Capacity {room['capacity']}",
               relation="Capacity")

# Display graph
plt.figure(figsize=(14, 9))

pos = nx.spring_layout(G, seed=42)

nx.draw(
    G,
    pos,
    with_labels=True,
    node_size=2200,
    font_size=8,
    arrows=True
)

edge_labels = nx.get_edge_attributes(G, "relation")

nx.draw_networkx_edge_labels(
    G, pos,
    edge_labels=edge_labels,
    font_size=7
)

plt.title("AI Smart Hostel - Semantic Knowledge Network")
plt.axis("off")
plt.tight_layout()
plt.show()

print("Knowledge Graph created successfully!")
print("Total Nodes:", G.number_of_nodes())
print("Total Relationships:", G.number_of_edges())
