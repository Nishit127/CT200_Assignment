from fastapi import APIRouter
from .database import SessionLocal
from .models import Document, Node, Selection
from .parser import read_pdf, parse_sections, generate_hash
from .llm import generate_test_cases
from .storage import (
    save_generation,
    get_all_generations,
    get_generation
)

router = APIRouter()


# =====================================================
# INGEST VERSION 1
# =====================================================
@router.post("/ingest")
def ingest():

    db = SessionLocal()

    document = Document(
        name="CT200 Manual",
        version=1
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    text = read_pdf("data/ct200_manual.pdf")
    sections = parse_sections(text)

    for section in sections:

        node = Node(
            document_id=document.id,
            heading=section["heading"],
            level=section["level"],
            parent_id=None,
            body=section["body"],
            content_hash=generate_hash(section["body"]),
            changed="No"
        )

        db.add(node)

    db.commit()

    return {
        "message": "Version 1 ingested successfully",
        "sections_saved": len(sections)
    }


# =====================================================
# INGEST VERSION 2
# =====================================================
@router.post("/ingest-v2")
def ingest_v2():

    db = SessionLocal()

    document = Document(
        name="CT200 Manual",
        version=2
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    text = read_pdf("data/ct200_manual_v2.pdf")
    sections = parse_sections(text)

    for section in sections:

        new_hash = generate_hash(section["body"])

        old_node = db.query(Node).filter(
            Node.heading == section["heading"],
            Node.document_id == 1
        ).first()

        changed = "No"

        if old_node:
            if old_node.content_hash != new_hash:
                changed = "Yes"

        node = Node(
            document_id=document.id,
            heading=section["heading"],
            level=section["level"],
            body=section["body"],
            parent_id=None,
            content_hash=new_hash,
            changed=changed
        )

        db.add(node)

    db.commit()

    return {
        "message": "Version 2 ingested successfully",
        "sections_saved": len(sections)
    }


# =====================================================
# LIST ALL NODES
# =====================================================
@router.get("/nodes")
def get_nodes():

    db = SessionLocal()

    nodes = db.query(Node).all()

    return [
        {
            "id": n.id,
            "heading": n.heading,
            "hash": n.content_hash,
            "changed": n.changed
        }
        for n in nodes
    ]


# =====================================================
# GET NODE BY ID
# =====================================================
@router.get("/node/{node_id}")
def get_node(node_id: int):

    db = SessionLocal()

    node = db.query(Node).filter(Node.id == node_id).first()

    if node is None:
        return {"message": "Node not found"}

    return {
        "id": node.id,
        "heading": node.heading,
        "body": node.body,
        "hash": node.content_hash,
        "changed": node.changed
    }


# =====================================================
# SEARCH
# =====================================================
@router.get("/search")
def search(q: str):

    db = SessionLocal()

    nodes = db.query(Node).filter(
        Node.heading.contains(q) |
        Node.body.contains(q)
    ).all()

    return [
        {
            "id": n.id,
            "heading": n.heading
        }
        for n in nodes
    ]


# =====================================================
# SHOW CHANGED SECTIONS
# =====================================================
@router.get("/changes")
def changes():

    db = SessionLocal()

    nodes = db.query(Node).filter(
        Node.document_id == 2,
        Node.changed == "Yes"
    ).all()

    return [
        {
            "id": n.id,
            "heading": n.heading,
            "changed": n.changed
        }
        for n in nodes
    ]


# =====================================================
# CREATE SELECTION
# =====================================================
@router.post("/selection")
def create_selection(name: str, version: int, node_ids: str):

    db = SessionLocal()

    selection = Selection(
        name=name,
        version=version,
        node_ids=node_ids
    )

    db.add(selection)
    db.commit()
    db.refresh(selection)

    return {
        "selection_id": selection.id,
        "message": "Selection created successfully"
    }


# =====================================================
# GENERATE TEST CASES
# =====================================================
@router.post("/generate/{selection_id}")
def generate(selection_id: int):

    db = SessionLocal()

    selection = db.query(Selection).filter(
        Selection.id == selection_id
    ).first()

    if selection is None:
        return {
            "message": "Selection not found"
        }

    ids = [int(i.strip()) for i in selection.node_ids.split(",")]

    combined_text = ""

    for node_id in ids:

        node = db.query(Node).filter(
            Node.id == node_id
        ).first()

        if node:
            combined_text += node.heading + "\n"
            combined_text += node.body + "\n\n"

    output = generate_test_cases(combined_text)

    record = {
        "selection_id": selection.id,
        "selection_name": selection.name,
        "version": selection.version,
        "node_ids": ids,
        "generated_text": output,
        "hashes": []
    }

    for node_id in ids:

        node = db.query(Node).filter(Node.id == node_id).first()

        if node:
            record["hashes"].append(
                {
                    "node_id": node.id,
                    "hash": node.content_hash
                }
            )

    save_generation(record)

    return record


# =====================================================
# VIEW ALL GENERATED TEST CASES
# =====================================================
@router.get("/generations")
def generations():

    return get_all_generations()


# =====================================================
# STALENESS CHECK
# =====================================================
@router.get("/staleness/{selection_id}")
def staleness(selection_id: int):

    db = SessionLocal()

    generation = get_generation(selection_id)

    if generation is None:
        return {
            "message": "Generation not found"
        }

    stale = False
    changed_nodes = []

    for item in generation["hashes"]:

        node = db.query(Node).filter(
            Node.id == item["node_id"]
        ).first()

        if node:

            if node.content_hash != item["hash"]:

                stale = True

                changed_nodes.append(
                    {
                        "node_id": node.id,
                        "heading": node.heading
                    }
                )

    return {
        "selection_id": selection_id,
        "stale": stale,
        "changed_nodes": changed_nodes
    }