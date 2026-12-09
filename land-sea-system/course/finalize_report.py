"""After Word updates the contents, remove editor identity and inherited template metadata."""
from pathlib import Path
from docx import Document

file = Path(__file__).with_name("FleetOps_Course_Project.docx")
d = Document(file)
d.core_properties.author = "FleetOps project"
d.core_properties.last_modified_by = "FleetOps project"
for key, rel in list(d.part.rels.items()):
    if rel.reltype.endswith("/customXml"):
        d.part.drop_rel(key)
d.save(file)
