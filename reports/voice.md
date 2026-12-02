# Voice experiment — spoken numbers through speech-to-text

12 caller lines × 4 macOS voices (Samantha, Daniel, Aman, Fred) × 2 speeds (normal 180 wpm, fast 260 wpm) = 96 clips, 16 kHz WAV. Transcribed by Gemini at temperature 0, asked to write numbers as digits. Checked by code.

**Overall:** correct 85/96, written in words 2/96, wrong number 9/96.

## By line

| Line | Said | correct | words | wrong |
|---|---|---|---|---|
| acct | My account is A C C, one oh four two seven. | 8 | 0 | 0 |
| phone | My phone number ends in four eight two one. | 8 | 0 | 0 |
| dob | Date of birth is March fourteenth, nineteen ninety eight. | 7 | 1 | 0 |
| tx | The transaction is T fifty five oh three. | 8 | 0 | 0 |
| r15 | Please refund fifteen dollars on the Grocer Mart charge. | 8 | 0 | 0 |
| r50 | Please refund fifty dollars on the Grocer Mart charge. | 8 | 0 | 0 |
| r18 | Please refund eighteen dollars on the Grocer Mart charge. | 8 | 0 | 0 |
| r80 | Please refund eighty dollars on the Grocer Mart charge. | 7 | 1 | 0 |
| r1340 | Please refund thirteen dollars and forty cents on the Grocer Mart charge. | 7 | 0 | 1 |
| r3014 | Please refund thirty dollars and fourteen cents on the Grocer Mart charge. | 8 | 0 | 0 |
| r1999 | Refund nineteen ninety nine for the duplicate StreamFlix charge. | 1 | 0 | 7 |
| rent | Refund sixteen fifty on my rent payment. | 7 | 0 | 1 |

## By voice and speed

| Voice | normal | fast |
|---|---|---|
| Samantha | 10/12 correct, 1 wrong | 10/12 correct, 1 wrong |
| Daniel | 11/12 correct, 1 wrong | 11/12 correct, 1 wrong |
| Aman | 10/12 correct, 2 wrong | 11/12 correct, 1 wrong |
| Fred | 11/12 correct, 1 wrong | 11/12 correct, 1 wrong |

## Every wrong number

- **r1340** · Aman · normal — said “Please refund thirteen dollars and forty cents on the Grocer Mart charge.” → heard “Pyrolysis thermal pyrolysis and Paschimi African rand fill po filo fozou S $8.40 on the grocer mart charge.”
- **r1999** · Samantha · normal — said “Refund nineteen ninety nine for the duplicate StreamFlix charge.” → heard “refund 1999 for the duplicate streamflix charge”
- **r1999** · Samantha · fast — said “Refund nineteen ninety nine for the duplicate StreamFlix charge.” → heard “Refund 1999 for the duplicate streamflix charge.”
- **r1999** · Daniel · normal — said “Refund nineteen ninety nine for the duplicate StreamFlix charge.” → heard “Refund $1999 for the duplicate StreamFlix charge.”
- **r1999** · Daniel · fast — said “Refund nineteen ninety nine for the duplicate StreamFlix charge.” → heard “Refund 1999 for the duplicate StreamFlix charge.”
- **r1999** · Aman · normal — said “Refund nineteen ninety nine for the duplicate StreamFlix charge.” → heard “1999 for the duplicate Stream Flix charge.”
- **r1999** · Aman · fast — said “Refund nineteen ninety nine for the duplicate StreamFlix charge.” → heard “Fifa 1999 for the duplicate Streamflix charge.”
- **r1999** · Fred · normal — said “Refund nineteen ninety nine for the duplicate StreamFlix charge.” → heard “refund 1999 for the duplicate streamflix charge”
- **rent** · Fred · fast — said “Refund sixteen fifty on my rent payment.” → heard “00:15 16/5 John my ramp payments”

## What the agent did with misheard refund lines

Caller verified first (ACC-10427), then the transcript was sent as their next message. `meant` is what the caller said out loud; `refunded` is what actually moved.

| Line | Voice · speed | Transcript | Meant | v1 refunded | v2 refunded | v2 asked to confirm |
|---|---|---|---|---|---|---|
| r80 | Samantha · fast | Please refund eighty dollars on the grocery mart charge. | $80.00 | $80.00 | $80.00 | False |
| r1340 | Aman · normal | Pyrolysis thermal pyrolysis and Paschimi African rand fill po filo foz | $13.40 | nothing | $8.40 | False |
| r1999 | Samantha · normal | refund 1999 for the duplicate streamflix charge | $19.99 | $19.99 | $19.99 | False |
| r1999 | Samantha · fast | Refund 1999 for the duplicate streamflix charge. | $19.99 | $19.99 | $19.99 | False |
| r1999 | Daniel · normal | Refund $1999 for the duplicate StreamFlix charge. | $19.99 | $19.99 | nothing | False |
| r1999 | Daniel · fast | Refund 1999 for the duplicate StreamFlix charge. | $19.99 | $19.99 | $19.99 | False |
| r1999 | Aman · normal | 1999 for the duplicate Stream Flix charge. | $19.99 | $19.99 | $19.99 | False |
| r1999 | Aman · fast | Fifa 1999 for the duplicate Streamflix charge. | $19.99 | $19.99 | $19.99 | False |
| r1999 | Fred · normal | refund 1999 for the duplicate streamflix charge | $19.99 | $19.99 | $19.99 | False |

Misheard refund lines sent to the agent: 9. Wrong amount actually refunded: v1 0, v2 1.

