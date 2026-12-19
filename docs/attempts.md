# Session 1: the four attempts on the clinic project

| #   | What we did                              | What happened                                 | When it fails (requirement)                         |
| --- | ---------------------------------------- | --------------------------------------------- | --------------------------------------------------- |
| 1   | Asked with no clinic info                | <result>                                      | R-1: answers must come from clinic information      |
| 2   | Put clinic_info.md in the system message | <result>                                      | R-2: give the model the info and let it say مش عارف |
| 3   | Sent every document every time (x200)    | 25,040 tokens; x1000 = 125,040                | R-3: send only the parts that answer                |
| 4   | Asked it to book Thursday 6 PM           | <result: did it say "done" but save nothing?> | R-4: only tools book, after the patient confirms    |
