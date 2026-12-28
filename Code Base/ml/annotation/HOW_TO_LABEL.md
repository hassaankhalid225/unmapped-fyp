# How to label the posts

Two people label the same kind of posts, so we can measure how often they agree. The rules for
each label are in `Annotation-Guidelines.md` (`Research/05-Dataset-Annotation-Guidelines.md`).

## Set up (once per laptop)
```powershell
pip install label-studio
label-studio start
```
Open http://localhost:8080 and create an account. **Both annotators must use their own account in
the same Label Studio**, otherwise agreement cannot be measured. The simplest way is one laptop,
taking turns.

For each `.json` file, create a project, open **Settings → Labeling Interface → Code**, paste
`label_studio_ner.xml`, save, then **Import** the file.

| Order | File | Who labels it |
|---|---|---|
| 1 | `1_pilot_both.json` | A and B, separately |
| 2 | `2_overlap_both.json` | A and B, separately |
| 3 | `3_annotator_A.json` | A only |
| 3 | `4_annotator_B.json` | B only |

## Label one post
1. Read the post. The coloured spans are the computer's guess and are **often wrong**.
2. Delete wrong spans, fix their edges and add missing ones: `p` = PLACE, `a` = ANCHOR, `r` = ROUTE_HINT.
3. Click each PLACE and answer both questions: hidden / known / not_a_place, and tourist_worthy / not_worthy.
4. Choose the script, then **Submit**. A post with no place is also useful: remove all spans and submit.

Do not look at each other's labels in the pilot and overlap sets.

## Check agreement after the pilot
Export the pilot project as **JSON**, then:
```powershell
unmapped-ml agreement --ls-json pilot.json
```
- `token_kappa` **0.7 or higher:** continue with the other files.
- **Below 0.7:** discuss the posts you labelled differently, improve the guidelines, and label again.

Repeat the check on the overlap set.

## Finish
1. For posts where you disagree, the lead opens the task, corrects it and saves it **last**. The
   export keeps the latest version of each post.
2. Export every project as JSON and convert each one:
```powershell
unmapped-ml labelstudio export --ls-json overlap.json --out data\processed\gold_overlap.jsonl
```
If the command lists tasks without an answer, fix those in Label Studio and export again.

## What these posts are
The first kit holds 658 openly licensed snippets (Wikivoyage, Urdu Wikipedia, UCI Roman Urdu), not
social media. They are for practice and training, and must be reported as a separate source. Social
media posts come later, after the supervisor signs `Research/07-Ethics-Data-Collection.md`.
