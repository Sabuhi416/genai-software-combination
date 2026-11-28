# Notes on related work

Compiled from search-result summaries; not all full texts were available. Check items against the papers
before citing them.

## Data notes

- **PNAS 2024 (Yu and Romero, "Does the Use of Unusual Combinations of Datasets...") used ICPSR, not Papers
  with Code.** 30,000+ social-science publications, 5,000+ (arXiv v: 6,000+) ICPSR datasets. Also: smaller and
  less experienced teams use atypical combinations more often. Source: arXiv 2402.05024 listing; UMSI news.
- "From Searchable to Non-Searchable" (arXiv 2604.10258, submitted 2026-04-11, cs.HC): 200k+ ChatGPT
  conversations 2023-2025; about 80% non-searchable; searchable share declines over time; AI responses less diverse
  than Google for comparable searchable queries in most topics; AI response diversity predicts later query diversity.

## Literature closest to this study (software recombination)

| Work | What it found | What it leaves open |
|---|---|---|
| Daniotti, Wachs, Feng, Neffke, "Who is using AI to code?" (arXiv 2506.08945; Science 2026) | Classifier for AI-written Python functions on GitHub; ~29% of US Python functions AI-written by end 2024; AI use: +3.6% productivity, +2.2% new libraries, +3.5% new library combinations (new to user or globally); gains concentrated among experienced developers | Ecosystem-level concentration and atypicality of what people build; package creation (not commits) |
| Twist et al., "LLMs Love Python" (arXiv 2503.17181) | LLMs choose Python in 90-97% of benchmark tasks; favour NumPy, pandas, Matplotlib even when not required | Lab benchmark; does the bias show up in what humans publish? |
| Yeverechyahu, Mayya, Oestreicher-Singer (arXiv 2409.08379) | Copilot launch (Python supported, R not): more contributions, mostly iterative/maintenance, less capability innovation | Pre-ChatGPT; commits, not new packages |
| Doshi and Hauser (Sci. Adv. 2024) | GenAI: individual stories more creative, collective diversity lower | Lab experiment; field evidence missing |
| Answer.AI blog (2026-03-12) "So where are all the AI apps?" | PyPI new package creation >25,000 in March 2026, nearly double March 2025; little change in creation rates right after ChatGPT | External benchmark for our crawl counts |
| Rushter blog; Socket blog | ~30% more PyPI packages per week since 2025; npm reaching ~100k packages/month in early 2026 | Secondary sources |
| Slopsquatting studies (2025) | ~20% of LLM-recommended packages did not exist | Supply-chain risk; also a composition confound for PyPI counts |

## What is new here

1. Ecosystem-level (collective) measures of recombination for newly created packages, Uzzi-style atypicality
   with a degree-preserving null, as a time series across the ChatGPT release.
2. A text-based, externally validated measure of GenAI use attached to each package (README excess vocabulary,
   validated on AI-agent configuration files), so individual-level exploration and collective-level
   conventionality can be measured on the same products.
