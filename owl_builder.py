"""
owl_builder.py — Neural Grooves OWL Ontology Generator
Serializes a cognitive-semantic song analysis into OWL/RDF (Turtle format).

Ontology design follows:
- DOLCE-lite upper ontology conventions (Gangemi et al.)
- Lakoff & Narayanan (2025) cognitive semantics vocabulary
- Fillmore Frame Semantics for conceptual frames
"""

from rdflib import Graph, Namespace, URIRef, Literal, RDF, RDFS, OWL, XSD
from rdflib.namespace import SKOS, DCTERMS
import re
import datetime


# ── Namespaces ────────────────────────────────────────────────────────────────

NG   = Namespace("http://neural-grooves.org/ontology#")
SONG = Namespace("http://neural-grooves.org/song/")
DOLCE = Namespace("http://www.loa-cnr.it/ontologies/DOLCE-Lite.owl#")
FRAMENET = Namespace("https://framenet.icsi.berkeley.edu/fnReports/data/frame/")


def slugify(text: str) -> str:
    """Convert arbitrary text to a safe URI fragment."""
    text = re.sub(r"[^\w\s-]", "", text.lower())
    text = re.sub(r"[\s-]+", "_", text).strip("_")
    return text or "unknown"


def build_ontology(analysis: dict) -> str:
    """
    Given a song analysis dict (from Claude), build and return
    an OWL ontology serialized as Turtle (.ttl).
    """
    g = Graph()

    # Bind prefixes for readable output
    g.bind("ng",       NG)
    g.bind("song",     SONG)
    g.bind("dolce",    DOLCE)
    g.bind("framenet", FRAMENET)
    g.bind("skos",     SKOS)
    g.bind("dcterms",  DCTERMS)
    g.bind("owl",      OWL)
    g.bind("xsd",      XSD)

    # ── Ontology declaration ──────────────────────────────────────────────────

    onto_uri = NG["NeuralGroovesOntology"]
    g.add((onto_uri, RDF.type, OWL.Ontology))
    g.add((onto_uri, DCTERMS.title,
           Literal("Neural Grooves — Cognitive Semantics Song Ontology", lang="en")))
    g.add((onto_uri, DCTERMS.description,
           Literal("OWL ontology encoding embodied image schemas, conceptual frames, "
                   "and conceptual metaphors extracted from song lyrics, following "
                   "Lakoff & Narayanan (2025) Neural Theory of Language.", lang="en")))
    g.add((onto_uri, DCTERMS.created,
           Literal(datetime.date.today().isoformat(), datatype=XSD.date)))
    g.add((onto_uri, DCTERMS.source,
           Literal("Lakoff, G. & Narayanan, S. (2025). The Neural Mind. U Chicago Press.")))

    # ── Class hierarchy ───────────────────────────────────────────────────────

    classes = {
        # Top-level cognitive constructs
        "CognitiveConstruct":    ("Cognitive Construct",
                                  "Abstract superclass for all cognitive-semantic entities."),
        "EmbodiedSchema":        ("Embodied Image Schema",
                                  "Pre-conceptual bodily schema grounding abstract thought "
                                  "(Lakoff & Johnson 1980; Lakoff & Narayanan 2025)."),
        "ConceptualFrame":       ("Conceptual Frame",
                                  "Gestalt structure of understanding — parts, roles, relations "
                                  "(Fillmore 1982; Lakoff & Narayanan 2025)."),
        "ConceptualMetaphor":    ("Conceptual Metaphor",
                                  "Cross-domain mapping from a physical source domain to an "
                                  "abstract target domain (Lakoff & Johnson 1980)."),
        "EmotionalValence":      ("Emotional Valence",
                                  "Affective polarity of a musical/linguistic expression."),
        "SongAnalysis":          ("Song Analysis",
                                  "A complete cognitive-semantic analysis of a song's lyrics."),
        "Song":                  ("Song", "A musical work with associated lyrics."),
        # Schema subclasses (primary embodied schemas from L&N Ch.1)
        "ContainerSchema":       ("Container Schema",
                                  "Interior / exterior / boundary structure. "
                                  "Source: bodily experience of rooms, vessels, the body itself."),
        "PathSchema":            ("Path Schema",
                                  "Source / goal / trajectory structure. "
                                  "Source: bodily movement through space."),
        "ForceSchema":           ("Force Schema",
                                  "Agent / patient / force-vector structure. "
                                  "Source: bodily experience of push, pull, resistance."),
        "UpDownSchema":          ("Up-Down Schema",
                                  "Vertical orientation relative to gravity. "
                                  "Source: standing, falling, posture."),
        "SourcePathGoalSchema":  ("Source-Path-Goal Schema",
                                  "Directed motion from origin to destination."),
        "ContactSchema":         ("Contact Schema",
                                  "Physical touching / connection between entities."),
        "BalanceSchema":         ("Balance Schema",
                                  "Symmetry and equilibrium of forces."),
        "CenterPeripherySchema": ("Center-Periphery Schema",
                                  "Spatial/conceptual centrality vs marginality."),
        "LinkSchema":            ("Link Schema",
                                  "Connection between two entities."),
        "NearFarSchema":         ("Near-Far Schema",
                                  "Proximity and distance relations."),
        "PartWholeSchema":       ("Part-Whole Schema",
                                  "Mereological containment of parts within wholes."),
        "FrontBackSchema":       ("Front-Back Schema",
                                  "Orientation based on canonical facing direction."),
    }

    # Schema name → class URI mapping
    SCHEMA_CLASS_MAP = {
        "CONTAINER":          NG["ContainerSchema"],
        "PATH":               NG["PathSchema"],
        "FORCE":              NG["ForceSchema"],
        "UP-DOWN":            NG["UpDownSchema"],
        "UP_DOWN":            NG["UpDownSchema"],
        "SOURCE-PATH-GOAL":   NG["SourcePathGoalSchema"],
        "SOURCE_PATH_GOAL":   NG["SourcePathGoalSchema"],
        "CONTACT":            NG["ContactSchema"],
        "BALANCE":            NG["BalanceSchema"],
        "CENTER-PERIPHERY":   NG["CenterPeripherySchema"],
        "CENTER_PERIPHERY":   NG["CenterPeripherySchema"],
        "LINK":               NG["LinkSchema"],
        "NEAR-FAR":           NG["NearFarSchema"],
        "NEAR_FAR":           NG["NearFarSchema"],
        "PART-WHOLE":         NG["PartWholeSchema"],
        "PART_WHOLE":         NG["PartWholeSchema"],
        "FRONT-BACK":         NG["FrontBackSchema"],
        "FRONT_BACK":         NG["FrontBackSchema"],
    }

    # Declare all classes
    for cls_name, (label, comment) in classes.items():
        cls_uri = NG[cls_name]
        g.add((cls_uri, RDF.type, OWL.Class))
        g.add((cls_uri, RDFS.label, Literal(label, lang="en")))
        g.add((cls_uri, RDFS.comment, Literal(comment, lang="en")))

    # Subclass relations
    subclasses = [
        ("EmbodiedSchema",        "CognitiveConstruct"),
        ("ConceptualFrame",       "CognitiveConstruct"),
        ("ConceptualMetaphor",    "CognitiveConstruct"),
        ("EmotionalValence",      "CognitiveConstruct"),
        ("ContainerSchema",       "EmbodiedSchema"),
        ("PathSchema",            "EmbodiedSchema"),
        ("ForceSchema",           "EmbodiedSchema"),
        ("UpDownSchema",          "EmbodiedSchema"),
        ("SourcePathGoalSchema",  "EmbodiedSchema"),
        ("ContactSchema",         "EmbodiedSchema"),
        ("BalanceSchema",         "EmbodiedSchema"),
        ("CenterPeripherySchema", "EmbodiedSchema"),
        ("LinkSchema",            "EmbodiedSchema"),
        ("NearFarSchema",         "EmbodiedSchema"),
        ("PartWholeSchema",       "EmbodiedSchema"),
        ("FrontBackSchema",       "EmbodiedSchema"),
    ]
    for child, parent in subclasses:
        g.add((NG[child], RDFS.subClassOf, NG[parent]))

    # ── Object properties ─────────────────────────────────────────────────────

    props = {
        "activatesSchema": ("activates schema",
                            "Links a song analysis to an embodied image schema it activates.",
                            "SongAnalysis", "EmbodiedSchema"),
        "activatesFrame":  ("activates frame",
                            "Links a song analysis to a conceptual frame it instantiates.",
                            "SongAnalysis", "ConceptualFrame"),
        "employsMetaphor": ("employs metaphor",
                            "Links a song analysis to a conceptual metaphor it uses.",
                            "SongAnalysis", "ConceptualMetaphor"),
        "hasSourceDomain": ("has source domain",
                            "The physical/bodily source domain of a conceptual metaphor.",
                            "ConceptualMetaphor", "EmbodiedSchema"),
        "groundsEmotion":  ("grounds emotion",
                            "Schema or metaphor that provides embodied grounding for an emotion.",
                            "EmbodiedSchema", "EmotionalValence"),
        "analyzedBy":      ("analyzed by",
                            "Links a song to its cognitive-semantic analysis.",
                            "Song", "SongAnalysis"),
        "hasRole":         ("has role",
                            "A conceptual frame has a participant role.",
                            "ConceptualFrame", None),
    }

    for prop_name, (label, comment, domain, range_) in props.items():
        p = NG[prop_name]
        g.add((p, RDF.type, OWL.ObjectProperty))
        g.add((p, RDFS.label, Literal(label, lang="en")))
        g.add((p, RDFS.comment, Literal(comment, lang="en")))
        g.add((p, RDFS.domain, NG[domain]))
        if range_:
            g.add((p, RDFS.range, NG[range_]))

    # Datatype properties
    data_props = {
        "hasValenceScore":  ("has valence score",
                             "Numerical valence: -1.0 (most negative) to +1.0 (most positive).",
                             XSD.decimal),
        "hasArousalScore":  ("has arousal score",
                             "Numerical arousal: 0.0 (calm) to 1.0 (highly energised).",
                             XSD.decimal),
        "hasLyricEvidence": ("has lyric evidence",
                             "Direct lyric phrase that activates this schema or metaphor.",
                             XSD.string),
        "hasEmotionalRole": ("has emotional role",
                             "How a schema contributes to the song's emotional meaning.",
                             XSD.string),
        "hasGrounding":     ("has grounding explanation",
                             "Explanation of how the physical source domain grounds the abstract target.",
                             XSD.string),
        "hasPrimaryEmotion":("has primary emotion",
                             "The dominant emotion detected in the lyrics.",
                             XSD.string),
        "hasSongSummary":   ("has song summary",
                             "Poetic summary of the song's emotional content.",
                             XSD.string),
        "hasAIImplication": ("has AI implication",
                             "What this analysis reveals about limits of non-embodied AI semantics.",
                             XSD.string),
    }

    for prop_name, (label, comment, xsd_type) in data_props.items():
        p = NG[prop_name]
        g.add((p, RDF.type, OWL.DatatypeProperty))
        g.add((p, RDFS.label, Literal(label, lang="en")))
        g.add((p, RDFS.comment, Literal(comment, lang="en")))
        g.add((p, RDFS.range, xsd_type))

    # ── Song individual ───────────────────────────────────────────────────────

    song_title  = analysis.get("song_title", "Unknown Song")
    artist      = analysis.get("artist", "Unknown Artist")
    song_slug   = slugify(f"{artist}_{song_title}")
    analysis_slug = f"analysis_{song_slug}"

    song_uri     = SONG[song_slug]
    analysis_uri = SONG[analysis_slug]

    g.add((song_uri, RDF.type,       NG["Song"]))
    g.add((song_uri, RDF.type,       OWL.NamedIndividual))
    g.add((song_uri, RDFS.label,     Literal(song_title, lang="en")))
    g.add((song_uri, DCTERMS.creator, Literal(artist, lang="en")))
    g.add((song_uri, NG["analyzedBy"], analysis_uri))

    # ── Analysis individual ───────────────────────────────────────────────────

    g.add((analysis_uri, RDF.type,  NG["SongAnalysis"]))
    g.add((analysis_uri, RDF.type,  OWL.NamedIndividual))
    g.add((analysis_uri, RDFS.label,
           Literal(f"Cognitive analysis of '{song_title}' by {artist}", lang="en")))

    if analysis.get("valence_score") is not None:
        g.add((analysis_uri, NG["hasValenceScore"],
               Literal(float(analysis["valence_score"]), datatype=XSD.decimal)))

    if analysis.get("arousal_score") is not None:
        g.add((analysis_uri, NG["hasArousalScore"],
               Literal(float(analysis["arousal_score"]), datatype=XSD.decimal)))

    if analysis.get("primary_emotion"):
        g.add((analysis_uri, NG["hasPrimaryEmotion"],
               Literal(analysis["primary_emotion"], lang="en")))

    if analysis.get("song_summary"):
        g.add((analysis_uri, NG["hasSongSummary"],
               Literal(analysis["song_summary"], lang="en")))

    if analysis.get("embodied_grounding_analysis"):
        g.add((analysis_uri, NG["hasGrounding"],
               Literal(analysis["embodied_grounding_analysis"], lang="en")))

    if analysis.get("ai_implications"):
        g.add((analysis_uri, NG["hasAIImplication"],
               Literal(analysis["ai_implications"], lang="en")))

    # ── Embodied schema individuals ───────────────────────────────────────────

    for i, schema in enumerate(analysis.get("embodied_schemas", [])):
        name = schema.get("schema", f"Schema{i}").upper().replace(" ", "_")
        schema_class = SCHEMA_CLASS_MAP.get(name, NG["EmbodiedSchema"])

        inst_uri = SONG[f"{analysis_slug}_schema_{slugify(name)}"]
        g.add((inst_uri, RDF.type, schema_class))
        g.add((inst_uri, RDF.type, OWL.NamedIndividual))
        g.add((inst_uri, RDFS.label,
               Literal(f"{name} schema in '{song_title}'", lang="en")))

        if schema.get("evidence"):
            g.add((inst_uri, NG["hasLyricEvidence"],
                   Literal(schema["evidence"], lang="en")))
        if schema.get("emotional_role"):
            g.add((inst_uri, NG["hasEmotionalRole"],
                   Literal(schema["emotional_role"], lang="en")))

        g.add((analysis_uri, NG["activatesSchema"], inst_uri))

    # ── Conceptual frame individuals ──────────────────────────────────────────

    for i, frame in enumerate(analysis.get("conceptual_frames", [])):
        frame_name = frame.get("frame", f"Frame{i}")
        frame_slug = slugify(frame_name)
        inst_uri = SONG[f"{analysis_slug}_frame_{frame_slug}"]

        g.add((inst_uri, RDF.type, NG["ConceptualFrame"]))
        g.add((inst_uri, RDF.type, OWL.NamedIndividual))
        g.add((inst_uri, RDFS.label,
               Literal(f"{frame_name} frame in '{song_title}'", lang="en")))

        if frame.get("description"):
            g.add((inst_uri, RDFS.comment,
                   Literal(frame["description"], lang="en")))

        # Roles as SKOS notes (lightweight — could be full individuals)
        for role in frame.get("key_roles", []):
            g.add((inst_uri, NG["hasRole"], Literal(role, lang="en")))

        # Try to link to FrameNet if name looks like a clean frame
        if re.match(r'^[A-Za-z_]+$', frame_name.replace(" ", "_")):
            fn_uri = FRAMENET[frame_name.replace(" ", "_")]
            g.add((inst_uri, SKOS.closeMatch, fn_uri))

        g.add((analysis_uri, NG["activatesFrame"], inst_uri))

    # ── Conceptual metaphor individuals ──────────────────────────────────────

    for i, metaphor in enumerate(analysis.get("conceptual_metaphors", [])):
        met_formula = metaphor.get("metaphor", f"Metaphor{i}")
        met_slug    = slugify(met_formula)
        inst_uri    = SONG[f"{analysis_slug}_metaphor_{met_slug}"]

        g.add((inst_uri, RDF.type, NG["ConceptualMetaphor"]))
        g.add((inst_uri, RDF.type, OWL.NamedIndividual))
        g.add((inst_uri, RDFS.label,
               Literal(met_formula, lang="en")))

        if metaphor.get("grounding"):
            g.add((inst_uri, NG["hasGrounding"],
                   Literal(metaphor["grounding"], lang="en")))

        for example in metaphor.get("examples", []):
            g.add((inst_uri, NG["hasLyricEvidence"],
                   Literal(example, lang="en")))

        # Try to infer source domain schema from formula
        formula_upper = met_formula.upper()
        for schema_key, schema_class in SCHEMA_CLASS_MAP.items():
            if schema_key.replace("_", "-") in formula_upper or schema_key in formula_upper:
                source_uri = SONG[f"{analysis_slug}_metaphor_{met_slug}_source"]
                g.add((source_uri, RDF.type, schema_class))
                g.add((source_uri, RDF.type, OWL.NamedIndividual))
                g.add((inst_uri, NG["hasSourceDomain"], source_uri))
                break

        g.add((analysis_uri, NG["employsMetaphor"], inst_uri))

    return g.serialize(format="turtle")