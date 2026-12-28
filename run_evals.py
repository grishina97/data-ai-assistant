import json
from ask import ask                                             # reuse our function from ask.py

with open("evals.json", encoding="utf-8") as f:
    tests = json.load(f)                                        # list of questions with expected words

passed = 0
for test in tests:
    answer, files = ask(test["question"])                       # ask our assistant
    answer_lower = answer.lower()                               # compare without upper/lower case issues
    missing = [w for w in test["must_include"] if w.lower() not in answer_lower]   # expected words not found

    if not missing:
        passed += 1
        print(f"PASS  {test['question']}")
    else:
        print(f"FAIL  {test['question']}")
        print(f"      missing: {missing}")                      # what was expected but not in the answer
        print(f"      sources: {files}")                        # which chunks were found
        print(f"      answer:  {answer[:200]}")                 # first 200 characters of the answer

print(f"\nResult: {passed}/{len(tests)} passed")