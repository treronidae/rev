# Reviewer / Study Quiz

cool app i made that's designed after the digital SAT.

## Run

```bash
py app.py
```

needs python 3.8+, and tkinter.

## Using the app

- Pick a section (All / FCS / ICT), how many questions, and whether to shuffle.
- The question is on the left and the answer choices are on the right.
- Click an answer, or press A-D / 1-4. A wrong answer shows why it is wrong,
  the correct answer, and an explanation. Answers lock once chosen.
- Back / Next (or the left and right arrow keys) move between questions. Answered
  questions keep their feedback when you return to them.
- The "Question X of N" button opens the question list. Filled boxes are answered,
  dashed boxes are unanswered, and a flag marks questions for review.
- "Mark" flags a question. "Directions" explains the controls.
- The timer counts up. Click Hide to hide it.
- Finish from the last question or the question list. Unanswered questions
  are counted as missed and appear in the review, and you can retry the missed ones.

## Make a standalone app (optional)

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name Reviewer app.py
```

The finished app is created in the `dist/` folder. Build it on the operating
system you want to run it on.


## Add or edit questions

Generate the sealed answer, then paste it into a new `q(...)` entry:

```bash
python -c "from questions import seal; print(seal('Question text?', 'B', 'Why B is right.', {'A': 'Why A is wrong.', 'C': 'Why C is wrong.', 'D': 'Why D is wrong.'}))"
```

```python
q(FCS, "Question text?", ["Option A", "Option B", "Option C", "Option D"], "<sealed output>"),
```

The question text must match exactly between `seal(...)` and `q(...)`. If it
doesn't, the file fails its self-check on import.