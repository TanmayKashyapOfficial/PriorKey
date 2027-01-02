"""Versioned exam metadata with explicit boundaries on what is verified.

No official question text or answer keys are stored here. Sources are linked so
profiles can be reviewed when an authority publishes a new version.
"""
from copy import deepcopy


CATALOG = {
    "general": {
        "id": "general",
        "name": "Use my uploaded syllabus and paper pattern",
        "system": "User supplied",
        "region": "Set by uploaded materials",
        "version": "user-provided",
        "status": "user_defined",
        "subjects": [],
        "components": [],
        "guidance": "Treat the uploaded syllabus and paper pattern as the authority. "
                    "Do not assume a national exam format or infer an unsupported marking scheme.",
        "caveats": ["No official examination rules are applied unless they are present in the uploaded files."],
        "sources": [],
    },
    "upsc-cse-prelims-2026": {
        "id": "upsc-cse-prelims-2026",
        "name": "UPSC Civil Services Preliminary Examination 2026",
        "system": "India · Union Public Service Commission",
        "region": "India",
        "version": "2026 official notice",
        "status": "verified_scoring_rules",
        "subjects": ["General Studies I", "General Studies II (CSAT)"],
        "components": [
            {"id": "gs1", "name": "General Studies Paper I", "kind": "objective", "question_count": 100,
             "duration_minutes": 120, "maximum_marks": 200, "correct_marks": "2", "incorrect_penalty": "2/3",
             "unanswered_marks": "0", "qualifying": False},
            {"id": "csat", "name": "General Studies Paper II (CSAT)", "kind": "objective", "question_count": 80,
             "duration_minutes": 120, "maximum_marks": 200, "correct_marks": "5/2", "incorrect_penalty": "5/6",
             "unanswered_marks": "0", "qualifying": True, "qualifying_marks": 66},
        ],
        "guidance": "This profile is the 2026 Preliminary Examination only. Keep GS I and CSAT separate. "
                    "CSAT is qualifying at 33 percent; do not combine its score with GS I. A blank response earns zero.",
        "caveats": ["Historical 2026 profile. Do not reuse as a 2027 rule set until UPSC publishes and this profile reviews the 2027 notice."],
        "sources": [{"title": "UPSC Civil Services (Preliminary) Examination 2026 notice", "url": "https://upsc.gov.in/uploads/2026/05/Civil-Services-Preliminary-Examination-2026-Notice-E.pdf", "authority": "UPSC", "version": "2026", "checked": "2027-01-01"}],
    },
    "upsc-cse-2027": {
        "id": "upsc-cse-2027",
        "name": "UPSC Civil Services Examination 2027",
        "system": "India · Union Public Service Commission",
        "region": "India",
        "version": "2027 calendar published; CSE notice not yet available",
        "status": "source_review_required",
        "subjects": ["Preliminary General Studies", "CSAT", "Mains General Studies I–IV", "Essay", "Optional subject"],
        "components": [],
        "guidance": "Do not assume the 2026 pattern is unchanged. Wait for the official 2027 CSE notice, then verify scheme, syllabus, "
                    "paper counts, durations and marking before enabling scoring.",
        "caveats": ["The UPSC 2027 annual calendar is not a CSE examination notice or a complete marking scheme."],
        "sources": [{"title": "UPSC annual examination calendar 2027", "url": "https://cms.upsc.gov.in/examination-calendar/", "authority": "UPSC", "version": "2027 calendar", "checked": "2027-01-01"}],
    },
    "upsc-cse-mains-2026": {
        "id": "upsc-cse-mains-2026",
        "name": "UPSC Civil Services Main Examination 2026",
        "system": "India · Union Public Service Commission",
        "region": "India",
        "version": "2026 official notice",
        "status": "verified_structure_no_auto_grading",
        "subjects": ["Essay", "General Studies I–IV", "Optional subject papers I–II", "Indian language", "English"],
        "components": [
            {"id": "merit-papers", "name": "Essay, GS I–IV and Optional I–II", "kind": "subjective", "paper_count": 7, "marks_each": 250, "duration_minutes_each": 180, "qualifying": False},
            {"id": "language-papers", "name": "Indian Language and English", "kind": "subjective", "paper_count": 2, "marks_each": 300, "duration_minutes_each": 180, "qualifying": True},
        ],
        "guidance": "Use the exact 2026 notice and the candidate's optional subject syllabus. Mains answers are subjective; "
                    "do not calculate an automated score without an applicable official rubric and human review.",
        "caveats": ["Structure is catalogued; no essay or answer-evaluation benchmark has been validated.", "Historical 2026 profile; refresh when a later notice is published."],
        "sources": [{"title": "UPSC Civil Services (Preliminary) Examination 2026 notice, including CSE scheme and syllabus", "url": "https://upsc.gov.in/uploads/2026/05/Civil-Services-Preliminary-Examination-2026-Notice-E.pdf", "authority": "UPSC", "version": "2026", "checked": "2027-01-01"}],
    },
    "jee-main-2027": {
        "id": "jee-main-2027",
        "name": "JEE Main 2027",
        "system": "India · National Testing Agency",
        "region": "India",
        "version": "2027 bulletin listed; details not independently reviewed",
        "status": "source_review_required",
        "subjects": ["Mathematics", "Physics", "Chemistry", "B.E./B.Tech", "B.Arch", "B.Planning"],
        "components": [],
        "guidance": "Do not apply question counts, section choices, duration, or marking from a previous year. "
                    "Use the current official bulletin for the selected paper and session.",
        "caveats": ["The official portal lists a 2027 bulletin and syllabus, but the pattern has not been extracted and checked in this build.", "Paper 1, Paper 2A and Paper 2B are distinct assessment routes."],
        "sources": [
            {"title": "JEE (Main) 2027 Information Bulletin", "url": "https://jeemain.nta.nic.in/document/information-bulletin-2027/", "authority": "NTA", "version": "2027", "checked": "2027-01-01"},
            {"title": "JEE (Main) 2027 syllabus", "url": "https://jeemain.nta.nic.in/document/syllabus-2027/", "authority": "NTA", "version": "2027", "checked": "2027-01-01"},
        ],
    },
    "neet-ug-2026": {
        "id": "neet-ug-2026",
        "name": "NEET (UG) 2026",
        "system": "India · National Testing Agency",
        "region": "India",
        "version": "2026 official bulletin listed; pattern not independently reviewed",
        "status": "source_review_required",
        "subjects": ["Physics", "Chemistry", "Biology"],
        "components": [],
        "guidance": "Do not reuse a prior-year NEET format without checking the 2026 official bulletin. "
                    "Educational explanations must not be presented as clinical advice.",
        "caveats": ["The official site lists the 2026 bulletin and syllabus, but the detailed scoring rules were not readable during this research pass."],
        "sources": [
            {"title": "NEET (UG) 2026 Information Bulletin", "url": "https://neet.nta.nic.in/document/information-bulletin-english/", "authority": "NTA", "version": "2026", "checked": "2027-01-01"},
            {"title": "NTA notice confirming NEET (UG) 2026 syllabus", "url": "https://www.nta.ac.in/Download/Notice/Notice_20260108180635.pdf", "authority": "NTA", "version": "2026", "checked": "2027-01-01"},
        ],
    },
    "cbse-class-10-2026-27": {
        "id": "cbse-class-10-2026-27",
        "name": "CBSE Class X · 2026–27",
        "system": "India · Central Board of Secondary Education",
        "region": "India",
        "version": "2026–27 subject-specific SQP and marking schemes",
        "status": "subject_specific_sources",
        "context_label": "Exact subject and course option",
        "subjects": ["Mathematics Basic", "Mathematics Standard", "Science", "Social Science", "English", "Hindi", "Computer Applications", "Other listed languages and subjects"],
        "components": [],
        "guidance": "Ask for the exact subject and course option. Follow that subject's 2026–27 sample question paper and marking scheme; "
                    "do not infer one shared Class X pattern or negative-marking rule.",
        "caveats": ["The catalogued page lists subject-specific sample papers and marking schemes; no complete subject benchmark is included."],
        "sources": [{"title": "CBSE Class X 2026–27 sample question papers and marking schemes", "url": "https://cbseacademic.nic.in/SQP_CLASSX_2026-27.html", "authority": "CBSE", "version": "2026–27", "checked": "2027-01-01"}],
    },
    "cbse-class-12-2026-27": {
        "id": "cbse-class-12-2026-27",
        "name": "CBSE Class XII · 2026–27",
        "system": "India · Central Board of Secondary Education",
        "region": "India",
        "version": "2026–27 subject-specific SQP and marking schemes",
        "status": "subject_specific_sources",
        "context_label": "Exact subject and course option",
        "subjects": ["Physics", "Chemistry", "Biology", "Mathematics", "Computer Science", "Economics", "English", "Other listed languages and subjects"],
        "components": [],
        "guidance": "Ask for the exact subject and course option. Follow that subject's 2026–27 sample question paper and marking scheme; "
                    "do not infer one shared Class XII pattern or negative-marking rule.",
        "caveats": ["The catalogued page lists subject-specific sample papers and marking schemes; no complete subject benchmark is included."],
        "sources": [{"title": "CBSE Class XII 2026–27 sample question papers and marking schemes", "url": "https://cbseacademic.nic.in/SQP_CLASSXii_2026-27.html", "authority": "CBSE", "version": "2026–27", "checked": "2027-01-01"}],
    },
    "gaokao": {
        "id": "gaokao",
        "name": "Gaokao · regional profile required",
        "system": "China · National College Entrance Examination",
        "region": "Province/municipality required",
        "version": "no universal national pattern encoded",
        "status": "region_required",
        "context_label": "Province/municipality, year and subject-selection pathway",
        "subjects": ["Chinese", "Mathematics", "Foreign language", "Physics", "Chemistry", "Biology", "History", "Geography", "Politics"],
        "components": [],
        "guidance": "Require the province/municipality, year, and local subject-selection model before applying any syllabus or scoring rules. "
                    "National and regional arrangements must not be blended.",
        "caveats": ["The Ministry of Education describes multiple provincial reform models. No province-specific current profile has been validated here."],
        "sources": [
            {"title": "China Ministry of Education · high-school proficiency examination guidance", "url": "https://www.moe.gov.cn/srcsite/A06/s3732/201808/t20180807_344610.html", "authority": "Ministry of Education of China", "version": "2018 guidance", "checked": "2027-01-01"},
            {"title": "China Ministry of Education · eight provinces' reform plans", "url": "https://www.moe.gov.cn/jyb_xwfb/gzdt_gzdt/s5987/201904/t20190424_379274.html", "authority": "Ministry of Education of China", "version": "2019 plans", "checked": "2027-01-01"},
        ],
    },
    "oxford-2027-entry": {
        "id": "oxford-2027-entry",
        "name": "Oxford undergraduate · course assessment required",
        "system": "United Kingdom · University of Oxford",
        "region": "Course-specific",
        "version": "2027 entry guidance",
        "status": "course_required",
        "context_label": "Oxford course, entry year and named assessment",
        "subjects": ["Mathematics", "Physics", "Chemistry", "Biology", "Computer Science", "Economics", "Academic reasoning", "Essay writing"],
        "components": [],
        "guidance": "Require the chosen course and entry year. Oxford uses course-specific assessments; select only the named current assessment "
                    "(for example ESAT, TMUA, TARA, UCAT, LNAT or another course requirement) shown on the official course page.",
        "caveats": ["Oxford does not have one universal admissions examination. No subject benchmark or question bank is included."],
        "sources": [{"title": "Oxford undergraduate admissions tests", "url": "https://www.ox.ac.uk/admissions/undergraduate/applying/guide-for-applicants/admissions-tests", "authority": "University of Oxford", "version": "2027 entry guidance", "checked": "2027-01-01"}],
    },
    "russia-medical": {
        "id": "russia-medical",
        "name": "Russian medical education · institution and stage required",
        "system": "Russia · university assessment / professional accreditation",
        "region": "University and assessment stage required",
        "version": "no universal examination encoded",
        "status": "institution_required",
        "context_label": "University, program and assessment stage",
        "subjects": ["Anatomy", "Physiology", "Biochemistry", "Histology", "Pathology", "Pharmacology", "Microbiology", "Medical terminology", "Clinical sciences"],
        "components": [],
        "guidance": "First distinguish a university course assessment from state final attestation and professional accreditation. "
                    "Require the institution, program, stage, and applicable official rubric before scoring.",
        "caveats": ["Primary specialist accreditation is a professional process and is not a universal medical-school examination. The cited structure is institution-specific."],
        "sources": [{"title": "Siberian State Medical University · primary specialist accreditation", "url": "https://www.ssmu.ru/nauka/structura-nauka/upps/moas/accreditation_primary/", "authority": "Siberian State Medical University", "version": "page accessed 2027-01-01", "checked": "2027-01-01"}],
    },
}


def list_profiles():
    """Return public profile metadata; never expose mutable registry objects."""
    return [deepcopy(profile) for profile in CATALOG.values()]


def get_profile(profile_id):
    profile = CATALOG.get(profile_id)
    return deepcopy(profile) if profile else None


def profile_guidance(profile_id, details=""):
    profile = CATALOG.get(profile_id)
    if profile is None:
        raise KeyError(profile_id)
    guidance = profile["guidance"]
    if profile.get("context_label") and details.strip():
        guidance += f" Candidate supplied context ({profile['context_label']}): {details.strip()[:300]}"
    return guidance
