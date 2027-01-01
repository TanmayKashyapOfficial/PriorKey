# PriorKey: product research and opportunity

**Research date:** 1 January 2027  
**Scope:** Indian college and competitive exam preparation, with product observations from PriorKey’s public page and repository. This is desk research, not primary customer research.

## What the current product does

PriorKey accepts past-paper PDFs, a syllabus, optional notes, and a student-provided Gemini API key. It extracts questions, ranks topics using paper frequency, marks, and recency, then generates a revision sheet. It also offers a paid 30-day pass for ₹29 when Razorpay is configured. The live page requires an API key from Google AI Studio and currently positions results as important questions and quick revision.

## Real student problems the product can address

1. **Unclear next action under time pressure.** A ranked topic list does not say what to do today, how long to spend, or when to revisit it. Students still have to translate analysis into a routine.
2. **Past papers can be stale evidence.** A topic’s past frequency is useful only if the syllabus and paper scheme still apply. Older papers can reflect a different course code, scheme, or topic coverage.
3. **Predictions can create false confidence.** Frequency is a prioritization clue, not a probability of appearing. A low-ranked topic may still matter, and an AI-generated answer needs source checking.
4. **Study products have a trust and setup cost.** The current flow asks students to get a Gemini API key before trying their own files. That adds friction and raises questions about key and document handling.
5. **Knowing something is not the same as recalling it in an exam.** A revision sheet is passive material unless it prompts students to retrieve an answer, check it, and return to weak topics later.

## Evidence

- A meta-analysis of ten learning techniques found strong support for practice testing and distributed practice. Its averages were substantial, but the authors note that much of the evidence is about surface academic outcomes and near transfer, with less evidence for deep learning and far transfer. It synthesizes studies available through 2014, so it is a learning-method signal, not a claim about this product’s outcomes. [Dunlosky et al. / Frontiers in Education](https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2021.581216/full)
- A 2024 study of spaced retrieval across nine introductory STEM courses reports that spacing effects were not uniform across course contexts. This argues for letting students check and adapt their plan instead of promising a fixed “optimal” schedule. [Study record](https://link.springer.com/article/10.1186/s40594-024-00468-5)
- A 2024 Lokniti-CSDS survey summary covered 1,003 UPSC aspirants in Delhi and reported several forms of emotional strain. It signals pressure in a competitive-exam segment; it does not represent all Indian college students or prove demand for PriorKey. [Survey summary](https://appxcontent.kaxa.in/notes/2024-08-02-0.4513912338838073.pdf#page=11)
- General Indian edtech market material points to demand for exam preparation and low-cost test-prep offers, but the available sources do not establish willingness to pay for this exact workflow. Pricing should be validated with real conversion and retention data, not inferred from market size.

## Product recommendation

Make PriorKey an **exam sprint planner grounded in paper evidence**. The first useful result should answer:

- What is one worthwhile topic to recall today?
- Why did it surface (papers, marks, recency)?
- What question can I answer from memory?
- When should I see this topic again?
- Which papers and syllabus version informed the plan?

Keep every frequency signal explicitly non-predictive. A future version should let students identify the current syllabus or paper scheme and flag older evidence as potentially stale. Make a guided sample available before asking for a key. Use retrieval practice and spaced returns as a user-controlled checklist, not a guarantee of marks.

## Monetization and validation

Keep the existing ₹29 / 30-day offer as a hypothesis while measuring it. The current bring-your-own-key requirement may lower the operator’s model cost, but it also creates a major conversion hurdle and means the pass is not the whole cost to the student. Before changing price or removing the key requirement, measure:

- sample-to-upload conversion;
- key setup completion and failure rate;
- payment conversion at ₹29;
- repeat use during the 30-day window;
- refunds, support load, and cost per completed analysis.

A sustainable paid offer needs a clear outcome, low failure cost, and real unit economics. This desk research does not prove profitability.

## Research limits and next validation

Search results did not surface a strong recent India-wide study of ordinary university students’ exact revision workflow, nor a direct willingness-to-pay study for syllabus-aware paper analysis. Interview 8–12 students preparing for different exams and inspect their real paper/syllabus folders. Ask them to show how they decide what to study next, where they get papers, what they do when schemes change, and whether they would pay after seeing a sample result. Test the ₹29 offer with real behavior before raising it.

## Sources

- [PriorKey public product](https://prior-key.vercel.app/)
- [PriorKey repository](https://github.com/TanmayKashyapOfficial/PriorKey)
- [Practice testing and distributed practice meta-analysis](https://www.frontiersin.org/journals/education/articles/10.3389/feduc.2021.581216/full)
- [Spaced retrieval across nine STEM courses (2024)](https://link.springer.com/article/10.1186/s40594-024-00468-5)
- [Lokniti-CSDS UPSC aspirant survey summary (2024)](https://appxcontent.kaxa.in/notes/2024-08-02-0.4513912338838073.pdf#page=11)
