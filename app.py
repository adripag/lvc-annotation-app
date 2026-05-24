from datetime import datetime
import pandas as pd
import streamlit as st
import gspread
from google.oauth2.service_account import Credentials
# ============================================================
# Page configuration
# ============================================================

st.set_page_config(
    page_title="LVC Annotation App",
    page_icon="📝",
    layout="wide"
)


# ============================================================
# Output file
# ============================================================

#OUTPUT_PATH = Path("outputs/lvc_annotations.csv")
#OUTPUT_PATH.parent.mkdir(exist_ok=True)

SPREADSHEET_NAME = "LVC Student Annotations"
WORKSHEET_NAME = "Sheet1"
# Credentials will be read from .streamlit/secrets.toml
# ============================================================
# Session state
# ============================================================

if "annotation_started" not in st.session_state:
    st.session_state.annotation_started = False

if "annotation_saved" not in st.session_state:
    st.session_state.annotation_saved = False

if "form_id" not in st.session_state:
    st.session_state.form_id = 0


# ============================================================
# Reset function
# ============================================================

def reset_annotation_form():
    """
    Increase form_id so Streamlit treats all input widgets as new widgets.
    This reliably clears the fields after starting a new annotation.
    """
    st.session_state.form_id += 1
    st.session_state.annotation_started = False
    st.session_state.annotation_saved = False


# ============================================================
# App title and instructions
# ============================================================

st.title("Light Verb Construction Annotation App")

st.markdown("""
This app supports the annotation of **Light Verb Constructions (LVCs)**.

Enter a sentence and a candidate construction, then apply the LVC decision tree step by step.
The app will suggest a label based on your answers, but you can still choose the final annotation.

The possible final labels are:

- **LVC.full**
- **LVC.cause**
- **Not LVC**
- **Uncertain**
""")


# ============================================================
# Student input
# ============================================================

st.header("1. Example to annotate")

fid = st.session_state.form_id

annotator = st.text_input(
    "Annotator name or code",
    placeholder="Example: your name",
    key=f"annotator_{fid}"
)

sentence = st.text_area(
    "Sentence",
    placeholder="Example: Felipe tomou dois banhos.",
    key=f"sentence_{fid}"
)

candidate = st.text_input(
    "Candidate construction",
    placeholder="Example: tomou dois banhos",
    key=f"candidate_{fid}"
)

col1, col2 = st.columns(2)

with col1:
    verb = st.text_input(
        "Verb",
        placeholder="Example: tomar",
        key=f"verb_{fid}"
    )

with col2:
    noun = st.text_input(
        "Noun or noun phrase",
        placeholder="Example: banhos",
        key=f"noun_{fid}"
    )


ready = bool(
    sentence.strip()
    and candidate.strip()
    and verb.strip()
    and noun.strip()
)

if not ready:
    st.info(
        "Please fill in the sentence, candidate construction, verb, and noun/noun phrase "
        "to begin the annotation."
    )
    st.stop()


if not st.session_state.annotation_started:
    if st.button("Start annotation"):
        st.session_state.annotation_started = True
        st.session_state.annotation_saved = False
        st.rerun()

    st.info("Click **Start annotation** when the example is ready.")
    st.stop()


# ============================================================
# Display current example
# ============================================================

st.divider()

st.header("2. Current example")

st.markdown("**Sentence**")
st.info(sentence)

col_a, col_b, col_c = st.columns(3)

with col_a:
    st.markdown("**Candidate construction**")
    st.write(candidate)

with col_b:
    st.markdown("**Verb**")
    st.write(verb)

with col_c:
    st.markdown("**Noun / noun phrase**")
    st.write(noun)


# ============================================================
# LVC decision tree
# ============================================================

st.divider()

st.header("3. LVC decision tree")

st.markdown("""
Answer the questions one by one.  
Each new question depends on your previous answer.

When you are unsure, choose **Uncertain** and explain the difficulty in the final observation field.
""")

answer_options = ["", "Yes", "No", "Uncertain"]

# Default values, so they always exist when saving
lvc_0 = ""
lvc_1 = ""
lvc_2 = ""
lvc_3 = ""
lvc_4 = ""
lvc_5 = ""
suggested_label = ""


# ------------------------------------------------------------
# LVC.0
# ------------------------------------------------------------

st.markdown("### LVC.0 — Abstract noun")

st.markdown("""
This first test checks whether the noun is **abstract**.

The noun should not simply name a concrete physical object, such as *cadeira*, *teclado*,
*mão*, *pessoa*, or *pedra*.

Some nouns may have both concrete and abstract readings. In that case, focus on how the noun
is used in the sentence.
""")

with st.expander("Examples for LVC.0"):
    st.markdown("""
**Nouns that pass this test**

- *prioridade*
- *festa*
- *fé*
- *nascimento*
- *distinção*
- *problema*
- *gol*

These nouns are not simply concrete physical objects.

**Nouns that usually do not pass this test**

- *cadeira*
- *teclado*
- *mão*
- *pessoa*
- *pedra*

These nouns name concrete entities or physical objects.

**Borderline case**

- *dinheiro* can be concrete when it refers to banknotes or bills.
- *dinheiro* can be more abstract when it refers to value used in transactions.

When you cannot be sure that the noun is concrete, you may choose **Yes** or **Uncertain** and continue.
""")

lvc_0 = st.radio(
    "Is the noun abstract, rather than a concrete physical object?",
    answer_options,
    horizontal=True,
    key=f"lvc_0_{fid}"
)

if lvc_0 == "No":
    suggested_label = "Not LVC"
    st.warning(
        "Suggested annotation: Not LVC. "
        "The noun does not pass the abstract noun test."
    )

elif lvc_0 in ["Yes", "Uncertain"]:

    # --------------------------------------------------------
    # LVC.1
    # --------------------------------------------------------

    st.markdown("### LVC.1 — Predicative noun")

    st.markdown("""
A noun is **predicative** when it names an **event**, **state**, **emotion**, **condition**,
**relation**, **speech act**, or **property** that normally involves participants.

Here, **participants** means the people, things, or situations that are part of the meaning
of the noun.

For example, *visita* is predicative because a visit normally involves someone who visits
and someone or somewhere visited.

By contrast, a non-predicative noun simply names an object, content, phenomenon, or entity
without expressing an event or state with participants.
""")

    with st.expander("Examples for LVC.1"):
        st.markdown("""
**Predicative nouns**

- *fazer uma visita*  
  *visita* refers to an event.  
  We can ask: who visited? who or what was visited?

- *fazer uma prece*  
  *prece* refers to an event.  
  We can ask: who prays? what do they pray for?

- *ter sintomas*  
  *sintomas* refers to a state or condition.  
  We can ask: who has the symptoms? what disease or condition causes them?

- *ter medo*  
  *medo* refers to a state or emotion.  
  We can ask: who feels fear? fear of what?

- *ter coragem*  
  *coragem* refers to a characteristic or property.  
  We can ask: who has courage?

- *ter contato*  
  *contato* refers to a relation.  
  We can ask: who is in contact with whom?

**Non-predicative nouns**

- *comprar uma cadeira*  
  *cadeira* names a concrete object.  
  It does not describe an event or state.

- *usar um teclado*  
  *teclado* names a concrete object.  
  It does not express an event/state by itself.

- *ler informações*  
  *informações* refers to informational content.  
  In these guidelines, informational content is not treated as a predicative noun for LVC annotation.

- *ver a chuva*  
  *chuva* refers to a natural phenomenon.  
  It is not treated here as a predicative noun for LVC annotation.
""")

    with st.expander("Optional hints for LVC.1: verb/adjective paraphrases"):
        st.markdown("""
These paraphrases are **only hints**. They are useful for deciding whether the noun is predicative,
but they are not definitive tests.

**Verb paraphrase**

If the abstract noun is related to a verb with similar meaning, the noun is probably predicative.

- *visita* → *visitar*  
  A visit normally has a visitor and a visited person/place.

- *decisão* → *decidir*  
  A decision normally has someone who decides.

- *explicação* → *explicar*  
  An explanation normally has someone who explains and something explained.

**Adjective paraphrase**

If the abstract noun is related to an adjective with similar meaning, the noun is probably predicative.

- *doença* → *doente*  
  Someone is ill.

- *coragem* → *corajoso*  
  Someone is courageous.

**Important caution**

A related verb or adjective is not enough by itself.

- Some LVCs have no simple related verb or adjective, such as *ter gripe*, *ter fé*, or *cometer um crime*.
- Some non-LVCs do have related verbs, such as *escrever um e-mail* → *enviar/e-mailar*.
- Some related forms change the meaning or argument structure, such as *ter um problema* vs. *ser problemático*.
""")

    lvc_1 = st.radio(
        "Does the noun name an event, state, emotion, condition, relation, speech act, or property?",
        answer_options,
        horizontal=True,
        key=f"lvc_1_{fid}"
    )

    if lvc_1 == "No":
        suggested_label = "Not LVC"
        st.warning(
            "Suggested annotation: Not LVC. "
            "The noun does not seem to name an event, state, emotion, condition, relation, speech act, or property."
        )

    elif lvc_1 in ["Yes", "Uncertain"]:

        # ----------------------------------------------------
        # LVC.2
        # ----------------------------------------------------

        st.markdown("### LVC.2 — Subject as participant of the noun")

        st.markdown("""
This test checks whether the **subject of the verb** is also a normal participant
in the event or state expressed by the noun.

In simpler terms: ask whether the subject is part of the noun's meaning.

For example, in *Felipe tomou dois banhos*, Felipe is the subject of *tomou* and also
the person who takes the baths. So Felipe is a participant of *banhos*.
""")

        with st.expander("Examples for LVC.2"):
            st.markdown("""
**Cases that pass this test**

- *Felipe tomou dois banhos.*  
  Subject of the verb: *Felipe*  
  Noun: *banhos*  
  Felipe is the person who takes the baths.  
  So the subject is a participant of the noun.

- *João fez uma visita à avó.*  
  Subject of the verb: *João*  
  Noun: *visita*  
  João is the visitor.  
  So the subject is a participant of the noun.

- *Maria tem medo de altura.*  
  Subject of the verb: *Maria*  
  Noun: *medo*  
  Maria is the experiencer of fear.  
  So the subject is a participant of the noun.

**Cases that do not pass this test**

- *O jornalista interrompeu a inauguração.*  
  Subject of the verb: *o jornalista*  
  Noun: *inauguração*  
  The journalist is the interrupter, not a normal participant required by the inauguration.

- *O relatório traz informações polêmicas.*  
  Subject of the verb: *o relatório*  
  Noun: *informações*  
  The report is the source or carrier of the information, not a semantic participant required by the noun.
""")

        with st.expander("Optional check for LVC.2: can the same participant appear inside the noun phrase?"):
            st.markdown("""
This is an optional syntactic check. It can help when you are unsure whether the verb's subject
is already a semantic argument of the noun.

Try to add another dependent to the noun that expresses the same role as the verb's subject.
If this sounds impossible or changes the interpretation, this may show that the subject is already
filling that role.

**Examples**

- *João está tomando banho* + *o banho do Pedro*  
  → *João está tomando o banho do Pedro* sounds wrong if *Pedro* is another bath taker.  
  This suggests that *João* is already the person taking the bath.

- *Pedro sofreu prejuízo com a compra* + *o prejuízo do José*  
  → *Pedro sofreu o prejuízo do José com a compra* sounds wrong if *José* is another affected person.  
  This suggests that *Pedro* is already the affected participant of *prejuízo*.

- *A Maria fez um aborto* + *o aborto da Joana*  
  → *A Maria fez o aborto da Joana* changes the interpretation.  
  The noun cannot easily be modified by another patient.

This check is not mandatory, and it can be tricky. Use it only as an aid for difficult cases.
""")

        lvc_2 = st.radio(
            "Is the verb's subject also a participant in the event or state named by the noun?",
            answer_options,
            horizontal=True,
            key=f"lvc_2_{fid}"
        )

        if lvc_2 in ["Yes", "Uncertain"]:

            # ------------------------------------------------
            # LVC.3
            # ------------------------------------------------

            st.markdown("### LVC.3 — Light verb")

            st.markdown("""
This test checks whether the verb is **semantically light**.

A verb is light when it does not add much lexical meaning of its own. Instead, it mainly
carries grammatical information such as tense, person, number, mood, and aspect.

In an LVC.full, the main event or state is expressed by the noun, not by the verb.
""")

            with st.expander("Examples for LVC.3"):
                st.markdown("""
**Cases where the verb is light**

- *realizar uma apresentação*  
  The main event is *apresentação*.  
  The verb *realizar* mostly helps verbalize the noun.

- *fazer uma visita*  
  The main event is *visita*.  
  The verb *fazer* is light.

- *ter dor de cabeça*  
  The main state is *dor de cabeça*.  
  The verb *ter* links the state to the subject.

- *estar com medo*  
  The main state is *medo*.  
  The verb *estar com* mainly marks the state as applying to the subject.

**Examples with *dar* that can be LVC.full**

- *João deu uma caminhada.*  
  The main event is *caminhada*.  
  João is the walker, and *a caminhada do João* refers to the same event.

- *Maria deu um sorriso.*  
  The main event/state is *sorriso*.  
  Maria is the person who smiles, and *o sorriso da Maria* refers to the same event/state.

- *A criança deu uma risada.*  
  The main event is *risada*.  
  The child is the person who laughs, and *a risada da criança* refers to the same event.

- *João deu um suspiro.*  
  The main event is *suspiro*.  
  João is the person who sighs, and *o suspiro do João* refers to the same event.

- *Maria deu uma olhada no texto.*  
  The main event is *olhada*.  
  Maria is the person who looks, and *a olhada da Maria no texto* refers to the same event.

**Cases where the verb is not light**

- *entrar com uma ação judicial*  
  The verb *entrar* adds an aspectual or initiating meaning.

- *dar uma opinião*  
  This is not LVC.full in these guidelines.  
  The verb *dar* does not only verbalize the noun *opinião*; it adds the idea that the opinion is expressed or communicated.

- *dar um presente à amiga*  
  The verb *dar* keeps its transfer meaning: someone gives an object to someone else.

- *dar dinheiro ao filho*  
  The verb *dar* keeps its transfer meaning.  
  *Dinheiro* is not functioning here as an event/state noun.

- *apresentar suas composições*  
  Here *apresentar* means to present/show something.  
  The verb contributes important lexical meaning.
""")

            lvc_3 = st.radio(
                "Does the verb mainly carry grammatical information, while the noun expresses the main event or state?",
                answer_options,
                horizontal=True,
                key=f"lvc_3_{fid}"
            )

            if lvc_3 == "No":
                suggested_label = "Not LVC"
                st.warning(
                    "Suggested annotation: Not LVC. "
                    "The verb does not seem to be semantically light."
                )

            elif lvc_3 in ["Yes", "Uncertain"]:

                # --------------------------------------------
                # LVC.4
                # --------------------------------------------

                st.markdown("### LVC.4 — Verbless NP reduction")

                st.markdown("""
This test checks whether we can remove the verb and build a noun phrase that still refers
to the same event or state.

Try to turn the subject of the verb into a dependent of the noun using a form like:

- *o/a NOUN de X*
- *o/a NOUN do João*
- *o/a NOUN da Maria*
- *o/a NOUN sobre X*
- *o/a NOUN a X*

The question is not only whether the phrase is grammatical. It must still refer to the same
event or state as the original candidate.
""")

                with st.expander("Examples for LVC.4"):
                    st.markdown("""
**Cases that pass this test**

- *João cometeu um deslize*  
  NP reduction: *o deslize do João*  
  Both refer to the same event.

- *O jogador cobrou um pênalti*  
  NP reduction: *o pênalti do jogador*  
  Both can refer to the same event of taking the penalty.

- *João fez uma visita à avó*  
  NP reduction: *a visita do João à avó*  
  Both refer to the same event.

- *O paciente recebeu a visita dos familiares*  
  NP reduction: *a visita dos familiares ao paciente*  
  Both refer to the same event.

- *João tem consciência do perigo*  
  NP reduction: *a consciência do João sobre o perigo*  
  Both refer to the same state.

- *João apresenta lesões*  
  NP reduction: *as lesões do João*  
  Both refer to the same state.

- *Maria deu uma olhada no texto*  
  NP reduction: *a olhada da Maria no texto*  
  Both refer to the same event.

**Cases that do not pass this test**

- *O jogador cobrou uma falta*  
  NP reduction: *a falta do jogador*  
  The meaning changes. It no longer clearly refers to taking the free kick.

- *O jogador provocou uma lesão*  
  NP reduction: *a lesão do jogador*  
  The meaning changes. It may mean that the player has the injury, not that he caused it.

- *O músico apresentou suas composições*  
  NP reduction: *as composições do músico*  
  This does not preserve the event of presenting.

**Important remarks**

- It is not enough for the reduced noun phrase to be grammatical.  
  It must preserve the same event or state.

- Shared subject or control is not enough by itself.  
  The NP-reduction test still has to work.

- Some nouns, especially nominalizations, can refer either to an event or to the result of an event.  
  If the reduced noun phrase can refer to the event, prefer the event reading.
""")

                with st.expander("Additional remarks: syntactic variants and verb selection"):
                    st.markdown("""
LVCs can have regular syntactic variants because the noun behaves like a regular syntactic dependent.

For example:

- *tomar banho*  
  → *o banho que eu tomei estava bom*

Apply the LVC tests to a **neutral form** of the construction whenever possible. If the construction
only works in a marked form, such as only in the passive, this may indicate a verbal idiom rather
than an LVC.

**Verb selection is not a separate criterion**

Some nouns prefer or select certain verbs:

- *fazer uma prece* sounds natural.
- *dar uma prece* does not.
- *fazer uma caminhada* and *dar uma caminhada* can both sound natural.

However, verb selection alone does not decide whether something is an LVC. The decision tree should
still be applied.
""")

                lvc_4 = st.radio(
                    "Can a noun phrase without the verb still refer to the same event or state?",
                    answer_options,
                    horizontal=True,
                    key=f"lvc_4_{fid}"
                )

                if lvc_4 == "Yes":
                    suggested_label = "LVC.full"
                    st.success(
                        "Suggested annotation: LVC.full. "
                        "The subject is a participant of the noun, the verb is light, and the NP reduction preserves the event/state."
                    )

                elif lvc_4 == "No":
                    suggested_label = "Not LVC"
                    st.warning(
                        "Suggested annotation: Not LVC. "
                        "The noun phrase without the verb does not refer to the same event/state."
                    )

                elif lvc_4 == "Uncertain":
                    suggested_label = "Uncertain"
                    st.info(
                        "Suggested annotation: Uncertain. "
                        "Explain in the observation field why the NP reduction is difficult to evaluate."
                    )

        elif lvc_2 == "No":

            # ------------------------------------------------
            # LVC.5
            # ------------------------------------------------

            st.markdown("### LVC.5 — Causative LVC")

            st.markdown("""
This test is used when the subject of the verb is **not** a normal participant of the noun.

Now ask whether the subject of the verb is the **cause** or **source** of the event or state
expressed by the noun.

In LVC.cause, the noun still expresses the event or state, but the verb introduces a causing
participant. The subject is not the person who experiences or performs the noun-event/state; instead,
it causes it, produces it, gives rise to it, or is its source.
""")

            with st.expander("Examples for LVC.5"):
                st.markdown("""
**Cases that may be LVC.cause**

- *A notícia provocou medo nos moradores.*  
  Noun: *medo*  
  The news is not the experiencer of fear.  
  The news causes the fear.

- *O remédio deu tontura no paciente.*  
  Noun: *tontura*  
  The medicine is not the experiencer of dizziness.  
  The medicine causes the dizziness.

- *A notícia deu medo nos moradores.*  
  Noun: *medo*  
  The news is not the experiencer of fear.  
  The news causes fear in the residents.

- *O calor deu sono nos alunos.*  
  Noun: *sono*  
  The heat is not the experiencer of sleepiness.  
  The heat causes the state.

- *A comida deu enjoo na criança.*  
  Noun: *enjoo*  
  The food is not the experiencer of nausea.  
  The food causes the state.

- *A queda deu dor nas costas.*  
  Noun: *dor nas costas*  
  The fall is not the experiencer of pain.  
  The fall causes the pain.

- *A lei deu direito aos trabalhadores.*  
  Noun: *direito*  
  The law is the source/cause of the right.

- *A chuva provocou um acidente.*  
  Noun: *acidente*  
  The rain is the cause of the accident.

**How to distinguish LVC.full and LVC.cause**

- Choose **LVC.full** when the subject is a normal participant of the noun.  
  Example: *Maria teve medo de altura.*  
  Maria is the experiencer of fear.

- Choose **LVC.cause** when the subject is an external cause or source of the noun.  
  Example: *A notícia deu medo em Maria.*  
  The news causes fear; Maria is the experiencer.

- **LVC.full has priority over LVC.cause.**  
  If the subject is a normal argument of the noun, follow the LVC.full path.

**Examples with *dar***

- *Maria deu um sorriso.*  
  Maria is the person who smiles. This follows the LVC.full path.

- *O remédio deu tontura no paciente.*  
  The medicine causes dizziness in the patient. This follows the LVC.cause path.

- *João deu um presente à amiga.*  
  *Dar* keeps its transfer meaning. This is not LVC.cause.

- *João deu uma opinião.*  
  *Dar* adds the idea of expressing or communicating the opinion. This is not LVC.full in these guidelines.

**Cases that are not LVC.cause**

- The verb expresses manner of causation, not only causation.
- The verb expresses modality.
- The verb expresses aspect and the subject is already a participant of the noun.
- The construction does not involve an event/state noun.
- The verb keeps a concrete transfer meaning, as in *dar um presente* or *dar dinheiro*.
""")

            with st.expander("Important rules for LVC.cause"):
                st.markdown("""
**1. LVC.cause can be regular and compositional**

Some causative constructions look very regular, especially with verbs such as *causar* or *provocar*.
They can still be annotated as **LVC.cause** if the subject is the external cause/source of the
event or state named by the noun.

- *A chuva provocou um acidente.*  
  The rain is the cause of the accident.

- *O remédio causou irritação no paciente.*  
  The medicine causes the irritation.

**2. Typically causative verbs can sometimes follow the LVC.full path**

A verb such as *provocar* is not automatically LVC.cause. The question is whether the subject is
an external cause or a normal argument of the noun.

- *O anúncio provocou uma reação inesperada.*  
  *Reação* normally involves what someone reacts to.  
  The announcement can be interpreted as an argument of *reação*.  
  Therefore, this may follow the **LVC.full** path rather than LVC.cause.

**3. Do not annotate as LVC.cause when the verb adds more than causation**

Do not choose LVC.cause if the verb mainly adds:

- manner of causation;
- modality;
- aspectual meaning;
- concrete transfer;
- communication or issuing of content.

**4. Diagnostic with dar**

- *O remédio deu tontura no paciente.*  
  The medicine causes dizziness. → possible **LVC.cause**

- *A notícia deu medo nos moradores.*  
  The news causes fear. → possible **LVC.cause**

- *Maria deu um sorriso.*  
  Maria is the person who smiles. → follow the **LVC.full** path

- *João deu um presente à amiga.*  
  *Dar* means concrete transfer. → **Not LVC**

- *João deu uma opinião.*  
  *Dar* adds the meaning of expressing/communicating the opinion. → **Not LVC.full** in these guidelines
""")

            with st.expander("Scope remarks: aspectual verbs and paraphrases"):
                st.markdown("""
These guidelines do **not** annotate most aspectual support verbs as LVCs, because the verb adds
change-of-state or phase meaning.

For example, with an event noun such as *caminhada*, a light verb construction may be possible:

- *dar/fazer uma caminhada* → possible **LVC.full**

But aspectual verbs usually add extra meaning:

- *começar uma caminhada*
- *continuar uma caminhada*
- *interromper uma caminhada*
- *terminar uma caminhada*

These are usually not LVC.full because the verb contributes aspectual meaning.

**Paraphrase caution**

The existence of a related verb or adjective is helpful but not decisive.

- *fazer uma visita* ≈ *visitar* → may be LVC.full
- *ter uma doença* ≈ *estar doente* → may be LVC.full
- *escrever um e-mail* ≈ *e-mailar/enviar e-mail* → not automatically LVC
- *dar uma opinião* ≈ *opinar* → not automatically LVC.full, because *dar* adds the idea of expressing/communicating
""")

            lvc_5 = st.radio(
                "Is the verb's subject the cause or source of the event/state named by the noun?",
                answer_options,
                horizontal=True,
                key=f"lvc_5_{fid}"
            )

            if lvc_5 == "Yes":
                suggested_label = "LVC.cause"
                st.success(
                    "Suggested annotation: LVC.cause. "
                    "The subject is not a normal participant of the noun, but it causes or gives rise to the event/state."
                )

            elif lvc_5 == "No":
                suggested_label = "Not LVC"
                st.warning(
                    "Suggested annotation: Not LVC. "
                    "The subject is neither a participant of the noun nor the cause/source of the event/state."
                )

            elif lvc_5 == "Uncertain":
                suggested_label = "Uncertain"
                st.info(
                    "Suggested annotation: Uncertain. "
                    "Explain in the observation field why it is difficult to decide whether the subject is a cause/source."
                )


# ============================================================
# Final annotation
# ============================================================

st.divider()

st.header("4. Final annotation")

st.markdown("**Suggested label based on the decision tree:**")

if suggested_label:
    st.info(suggested_label)
else:
    st.info("No final suggestion yet. Continue answering the questions.")

final_label = st.radio(
    "Choose the final classification:",
    ["", "LVC.full", "LVC.cause", "Not LVC", "Uncertain"],
    horizontal=True,
    key=f"final_label_{fid}"
)

confidence = st.slider(
    "How confident are you in this annotation?",
    min_value=1,
    max_value=5,
    value=3,
    key=f"confidence_{fid}"
)

comment = st.text_area(
    "Explain what made you choose this analysis. "
    "Mention which test was decisive, whether any example helped you decide, "
    "and whether you had doubts, comments, or observations.",
    key=f"comment_{fid}"
)

def get_worksheet():
    scopes = [
        "https://www.googleapis.com/auth/spreadsheets",
        "https://www.googleapis.com/auth/drive"
    ]

    # Read Google service-account credentials from Streamlit secrets.
    # Locally, create: .streamlit/secrets.toml
    # In deployment, add the same secrets in the cloud environment.
    credentials = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"],
        scopes=scopes
    )

    client = gspread.authorize(credentials)
    spreadsheet = client.open(SPREADSHEET_NAME)
    worksheet = spreadsheet.worksheet(WORKSHEET_NAME)

    return worksheet
# ============================================================
# Save function
# ============================================================

def save_annotation():
    worksheet = get_worksheet()

    row = [
        datetime.now().isoformat(timespec="seconds"),
        annotator,
        sentence,
        candidate,
        verb,
        noun,
        lvc_0,
        lvc_1,
        lvc_2,
        lvc_3,
        lvc_4,
        lvc_5,
        suggested_label,
        final_label,
        confidence,
        comment
    ]

    worksheet.append_row(row)

# ============================================================
# Save button and new annotation button
# ============================================================

st.divider()

st.header("5. Save annotation")

if st.button("Save annotation"):
    if not annotator.strip():
        st.warning("Please enter your annotator name or code.")

    elif not final_label:
        st.warning("Please choose a final classification before saving.")

    elif not suggested_label:
        st.warning("Please complete the decision tree before saving.")

    else:
        save_annotation()
        st.session_state.annotation_saved = True
        st.success("Annotation saved successfully.")

        st.markdown("Saved to Google Sheets.")


if st.session_state.annotation_saved:
    st.divider()

    if st.button("Start new annotation"):
        reset_annotation_form()
        st.rerun()


# ============================================================
# Optional: show saved annotations from Google Sheets
# ============================================================

st.divider()

with st.expander("Show saved annotations from Google Sheets"):
    try:
        worksheet = get_worksheet()
        records = worksheet.get_all_records()

        if records:
            saved_df = pd.DataFrame(records)
            st.dataframe(saved_df)
        else:
            st.info("No annotations saved yet.")

    except Exception as e:
        st.warning("Could not load saved annotations from Google Sheets.")
        st.code(str(e))