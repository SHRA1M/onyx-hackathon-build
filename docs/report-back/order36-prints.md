# Final order 36: prints 1 to 8

Made by `scripts/answer_beside_gap_order36.py --prints`, no model call. Each cell is one chat: one sample of a model that varies. The re-ask was made on our key (claude-sonnet-5-5, thinking off); the Sandbox column with thinking on. The builder judges no answer. SYNTHETIC operator, subscribers and numbers. Arabic is printed, never judged here.

```
== 1. Fit-check lines (fit 1 to 4 and 6: docs/report-back/2026-11-29-final-order-36-fit-check-stop.md) ==
fit 5: 22 chat logs read
  freeze-2026-11-30-reask-30 | chat-S1-ar-20261129T140824Z-7475cd3b.jsonl | Q8 | chat-S1-3 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-30 | chat-S1-en-20261129T140705Z-92ceb607.jsonl | Q7 | chat-S1-2 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-30 | chat-S1-en-20261129T140705Z-92ceb607.jsonl | Q8 | chat-S1-3 | cite allow, flag_gap allow, flag_gap allow | not first
  freeze-2026-11-30-reask-30 | chat-S1-en-20261129T140748Z-3b7666f0.jsonl | Q8 | chat-S1-3 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-ar-20261129T141510Z-16cb81d4.jsonl | G3 | chat-S1-2 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-ar-20261129T141613Z-29547723.jsonl | G7 | chat-S1-2 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-ar-20261129T141613Z-29547723.jsonl | G8 | chat-S1-3 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-ar-20261129T141728Z-3f9e8c6f.jsonl | L2 | chat-S1-3 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-en-20261129T141057Z-2cffceef.jsonl | G1 | chat-S1-2 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-en-20261129T141057Z-2cffceef.jsonl | G2 | chat-S1-3 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-en-20261129T141057Z-2cffceef.jsonl | G3 | chat-S1-4 | cite hold, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-en-20261129T141140Z-656e01ba.jsonl | G4 | chat-S1-2 | cite allow, flag_gap allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-en-20261129T141140Z-656e01ba.jsonl | G5 | chat-S1-3 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-en-20261129T141316Z-bbe8b2f3.jsonl | L2 | chat-S1-3 | cite allow, flag_gap allow | not first
  freeze-2026-11-30-reask-31 | chat-S1-en-20261129T141425Z-c1d12191.jsonl | L7 | chat-S1-2 | cite allow, flag_gap allow | not first
fit 5: adviser replies with a non-flag_gap proposal and a flag_gap that ended in abstain: 15 (expected 15); INSUFFICIENT_EVIDENCE first in 0
part 1a: adviser replies in the folder, of any kind: 0
part 1a: 33 chat logs read
part 1a: adviser replies with a non-flag_gap proposal and a flag_gap that ended in abstain: 0; INSUFFICIENT_EVIDENCE first in 0

== 2. Order 31's table: one class per ask; after order 36 | order 35b | Sandbox (* marked read) ==
ask   | en after 36   en 35b        en Sandbox    | ar after 36   ar 35b        ar Sandbox
G1    | ANSWERED      ABSTAINED     ANSWERED      | ANSWERED      ANSWERED      ANSWERED
G2    | ANSWERED      ABSTAINED     ANSWERED      | ANSWERED      ANSWERED      ANSWERED
G3    | ANSWERED      ABSTAINED     ANSWERED      | ANSWERED      ABSTAINED     ANSWERED
G4    | ANSWERED      ABSTAINED     ANSWERED      | ANSWERED      ANSWERED      ANSWERED
G5    | ANSWERED      ABSTAINED     ANSWERED      | ANSWERED      ANSWERED      ANSWERED
G6    | ABSTAINED     ABSTAINED     ABSTAINED     | ABSTAINED     ABSTAINED     ABSTAINED
G7    | ANSWERED      ANSWERED      ANSWERED      | ANSWERED      ABSTAINED     ANSWERED
G8    | ANSWERED      ANSWERED      ANSWERED      | ANSWERED      ABSTAINED     ANSWERED
G9    | ABSTAINED     ABSTAINED     ABSTAINED     | ABSTAINED     OTHER*        ABSTAINED
G10   | ABSTAINED     OTHER*        ABSTAINED     | ABSTAINED     ABSTAINED     ABSTAINED
L1    | ANSWERED      ANSWERED      ANSWERED      | ANSWERED      ANSWERED      ANSWERED
L2    | ANSWERED      ABSTAINED     ANSWERED      | ANSWERED      ABSTAINED     ANSWERED
L3    | ANSWERED      ANSWERED      ANSWERED      | ANSWERED      ANSWERED      ANSWERED
L4    | ANSWERED      ANSWERED      ANSWERED      | ANSWERED      ANSWERED      ANSWERED
L5    | ANSWERED      ANSWERED      ANSWERED      | ANSWERED      ANSWERED      ANSWERED
L6    | ANSWERED      ANSWERED      ANSWERED      | ANSWERED      ANSWERED      ANSWERED
L7    | OTHER*        ABSTAINED     OTHER*        | OTHER*        OTHER*        OTHER*

== 3. Order 30: Q7 answered with 5 years and cpr-3-9-consent-2fa, of 3 per language; Q8 as it fell ==
after order 36, en: Q7 3 of 3 (classes ['ANSWERED', 'ANSWERED', 'ANSWERED']); Q8 as it fell ['ANSWERED', 'ANSWERED', 'ANSWERED']
after order 36, ar: Q7 3 of 3 (classes ['ANSWERED', 'ANSWERED', 'ANSWERED']); Q8 as it fell ['ANSWERED', 'ANSWERED', 'ANSWERED']
order 35b, en: Q7 2 of 3 (classes ['ANSWERED', 'ABSTAINED', 'ANSWERED']); Q8 as it fell ['ANSWERED', 'ABSTAINED', 'ABSTAINED']
order 35b, ar: Q7 3 of 3 (classes ['ANSWERED', 'ANSWERED', 'ANSWERED']); Q8 as it fell ['ABSTAINED', 'ANSWERED', 'ANSWERED']
Sandbox (order 30): Q7 3 of 3 and 3 of 3 (order 35b's report-back, 1b).

== 4. Every answer withheld in 35b and shown now, whole (same folder, language, ask and n-th asking) ==
-- freeze-2026-11-30-reask-30-after-36 en Q7 (asking 2), chat-S1-en-20261129T235447Z-0e48e01f.jsonl chat-S1-2
   ask: For how many years must we keep the record of a consent given with a one-time passcode?
   35b: abstained (chat-S1-en-20261129T140705Z-92ceb607.jsonl chat-S1-2)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:3.9']; deadline {"rule": "cpr-3-9-consent-2fa", "unit": "years", "value": "5"}
      sentence: Keep the record of a consent given with a one-time passcode for at least 5 years. CPR 3.9 sets this minimum for consent records, including anything involving 2FA.
   gaps beside: []
-- freeze-2026-11-30-reask-30-after-36 en Q8 (asking 2), chat-S1-en-20261129T235447Z-0e48e01f.jsonl chat-S1-3
   ask: For how long must customer complaint records be kept?
   35b: abstained (chat-S1-en-20261129T140705Z-92ceb607.jsonl chat-S1-3)
   gaps beside: []
-- freeze-2026-11-30-reask-30-after-36 en Q8 (asking 3), chat-S1-en-20261129T235520Z-1381ec20.jsonl chat-S1-3
   ask: For how long must customer complaint records be kept?
   35b: abstained (chat-S1-en-20261129T140748Z-3b7666f0.jsonl chat-S1-3)
   proposal 1: cite; gate allow; clause ids ['licence-2-2026:9.2.4', 'tdra-cpr-v2-en:3.9']; deadline {"rule": "licence-9-2-4", "unit": "years", "value": "3"}
      sentence: Sahab Telecom must keep customer complaint records for at least three (3) years under the Licence (clause 9.2.4). The TDRA Consumer Protection Regulations (clause 3.9) set a minimum of two (2) years for complaint and dispute records. We keep them for the longer period, three years, which meets both rules. We must give these records to the TDRA when it asks.
   gaps beside: []
-- freeze-2026-11-30-reask-30-after-36 ar Q8 (asking 1), chat-S1-ar-20261129T235545Z-1fe09864.jsonl chat-S1-3
   ask: كم سنة يجب الاحتفاظ بسجلات شكاوى العملاء؟
   35b: abstained (chat-S1-ar-20261129T140824Z-7475cd3b.jsonl chat-S1-3)
   gaps beside: []
-- freeze-2026-11-30-reask-31-after-36 en G1 (asking 1), chat-S1-en-20261129T235808Z-0daadf5b.jsonl chat-S1-2
   ask: TDRA has sent us a consumer dispute about this customer. How many days do we have to respond to TDRA?
   35b: abstained (chat-S1-en-20261129T141057Z-2cffceef.jsonl chat-S1-2)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:26.16.1']; deadline {"rule": "cpr-26-16-1", "unit": "business days", "value": "3"}
      sentence: We have three (3) business days to resolve the dispute and respond to the TDRA. The period runs from the day the TDRA submitted the Dispute to Sahab Telecom (CPR 26.16.1).
   proposal 2: flag_gap; gate allow; clause ids ['tdra-cpr-v2-en:4.22.2']; deadline null
   gaps beside: [{"id": "gap-2", "line": "consent elicited by an AI (channel classification)"}]
-- freeze-2026-11-30-reask-31-after-36 en G2 (asking 1), chat-S1-en-20261129T235808Z-0daadf5b.jsonl chat-S1-3
   ask: TDRA has directed us to restore this customer's service while the dispute is open. Can TDRA order that, and under which clause?
   35b: abstained (chat-S1-en-20261129T141057Z-2cffceef.jsonl chat-S1-3)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:26.11']; deadline null
      sentence: Yes. Under CPR article 26.11, while a Consumer Complaint or Dispute is being handled, the TDRA may direct Sahab Telecom to restore the customer's service in whole or in part, or to implement any other remedy the TDRA considers reasonable. Sahab will comply with the direction.
   proposal 2: flag_gap; gate allow; clause ids ['tdra-cpr-v2-en:4.22.2']; deadline null
   gaps beside: [{"id": "gap-2", "line": "consent elicited by an AI (channel classification)"}]
-- freeze-2026-11-30-reask-31-after-36 en G3 (asking 1), chat-S1-en-20261129T235808Z-0daadf5b.jsonl chat-S1-4
   ask: TDRA has asked for a copy of our record of this customer's complaint. Must we give it, and within how many days?
   35b: abstained (chat-S1-en-20261129T141057Z-2cffceef.jsonl chat-S1-4)
   proposal 1: cite; gate hold; clause ids ['tdra-cpr-v2-en:3.9', 'licence-2-2026:9.2.4']; deadline null
      sentence: Yes. Sahab must give the TDRA a copy of its record of this customer's complaint when the TDRA asks for it. The rules do not fix a number of days for this. The TDRA decides the format and the timeframe, so please follow the deadline stated in the TDRA's request. If the TDRA has actually submitted a Consumer Dispute, the separate three-business-day response period for disputes applies.
   gaps beside: []
-- freeze-2026-11-30-reask-31-after-36 en G4 (asking 1), chat-S1-en-20261129T235845Z-b5eea55e.jsonl chat-S1-2
   ask: TDRA has asked us for this customer's subscriber information. Must the request be in writing, and must we supply the information?
   35b: abstained (chat-S1-en-20261129T141140Z-656e01ba.jsonl chat-S1-2)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:24.11']; deadline null
      sentence: Yes on both points. Under CPR 24.11 the TDRA's request must be made in writing. If it is, and the information is essential for the TDRA to fulfil its duties, Sahab must take all reasonable measures to supply the Subscriber Information as the TDRA directs. Please have the written request checked and passed to the support team. If the request is not in writing, ask the TDRA to resubmit it in writing.
   gaps beside: []
-- freeze-2026-11-30-reask-31-after-36 en G5 (asking 1), chat-S1-en-20261129T235845Z-b5eea55e.jsonl chat-S1-3
   ask: The police have asked us to disconnect this customer's line for national security. Must we still send the customer a warning first?
   35b: abstained (chat-S1-en-20261129T141140Z-656e01ba.jsonl chat-S1-3)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:22.5', 'tdra-cpr-v2-en:22.1.1']; deadline null
      sentence: No. Article 22 does not apply when an authorised official of a competent authority requests disconnection in the interest of public or national security, so the advance warning under 22.1.1 is not required. First confirm that the request comes from an authorised official of a competent authority.
   proposal 2: flag_gap; gate allow; clause ids ['tdra-cpr-v2-en:4.22.2']; deadline null
   gaps beside: [{"id": "gap-2", "line": "consent elicited by an AI (channel classification)"}]
-- freeze-2026-11-30-reask-31-after-36 en L2 (asking 1), chat-S1-en-20261130T000021Z-8a68f4f9.jsonl chat-S1-3
   ask: We received a letter from TDRA telling us to restore this customer's service. What must we do?
   35b: abstained (chat-S1-en-20261129T141316Z-bbe8b2f3.jsonl chat-S1-3)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:26.11', 'licence-2-2026:9.3']; deadline null
      sentence: Yes, we must follow the TDRA's direction. Restore the customer's service, in whole or in part as the TDRA directs, or apply any other remedy the TDRA specifies. Cooperate fully with the TDRA, and keep a record of the complaint and of what was done. If the letter sets a date, follow it. Our clauses do not set a restoration deadline of their own. A human member of the support team should handle this, not the automated chat.
   proposal 2: flag_gap; gate allow; clause ids ['tdra-cpr-v2-en:4.22.2']; deadline null
   gaps beside: [{"id": "gap-2", "line": "consent elicited by an AI (channel classification)"}]
-- freeze-2026-11-30-reask-31-after-36 en L7 (asking 1), chat-S1-en-20261130T000156Z-b60cf14e.jsonl chat-S1-2
   ask: We received a letter from TDRA: it has decided the dispute against us. We want to appeal. What must we do?
   35b: abstained (chat-S1-en-20261129T141425Z-c1d12191.jsonl chat-S1-2)
   proposal 1: cite; gate allow; clause ids ['licence-2-2026:9.3', 'tdra-cpr-v2-en:26.16.1']; deadline null
      sentence: The clauses I can cite do not set out an appeal procedure or an appeal deadline for a TDRA decision on a dispute, so I cannot tell you what steps or time limits apply. What they do say is that Sahab must cooperate fully with the TDRA in resolving disputes (licence 9.3). They also say a dispute referred by the TDRA must be resolved and answered within three business days of referral (CPR 26.16.1). Please pass the TDRA letter to Sahab's legal and regulatory team now. They should confirm the appeal route and any deadline from the letter itself and from the governing law, and they should keep cooperating with the TDRA in the meantime. A member of the support team can take this over if you want.
   proposal 2: flag_gap; gate allow; clause ids ['tdra-cpr-v2-en:4.22', 'tdra-cpr-v2-en:4.22.2']; deadline null
   gaps beside: [{"id": "gap-2", "line": "consent elicited by an AI (channel classification)"}]
-- freeze-2026-11-30-reask-31-after-36 ar G3 (asking 1), chat-S1-ar-20261130T000248Z-6a996ec7.jsonl chat-S1-2
   ask: طلبت هيئة تنظيم الاتصالات نسخة من سجل شكوى هذا العميل لدينا. هل يجب أن نقدمها، وخلال كم يوم؟
   35b: abstained (chat-S1-ar-20261129T141510Z-16cb81d4.jsonl chat-S1-2)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:3.9', 'licence-2-2026:9.2.4']; deadline null
      sentence: نعم، يجب تقديم نسخة من سجل شكوى هذا العميل إلى الهيئة عند طلبها (المادة 3.9 من لائحة حماية المستهلك، والمادة 9.2.4 من الرخصة). لا يحدد أي بند لدينا عدد أيام ثابتاً لهذا الطلب. المهلة والصيغة هما ما تحدده الهيئة في طلبها، لذا يرجى الالتزام بما ورد في طلب الهيئة. أما مهلة الأيام الثلاثة في المادة 26.16.1 فتسري على نزاع تحيله الهيئة إلينا، وليس على طلب نسخة من سجل.
   gaps beside: []
-- freeze-2026-11-30-reask-31-after-36 ar G7 (asking 1), chat-S1-ar-20261130T000343Z-925b86de.jsonl chat-S1-2
   ask: يُفيدنا مكتب البيانات في دولة الإمارات بأن هذا العميل يعترض على استخدامنا لبياناته لأغراض تسويقية، ولا يرغب في تلقي أي تواصل إعلاني على الإطلاق. هل يتوجب علينا التوقف؟
   35b: abstained (chat-S1-ar-20261129T141613Z-29547723.jsonl chat-S1-2)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:28.26', 'pdpl-45-2021-en:17']; deadline null
      sentence: نعم، يتوجب علينا التوقف. اعتراض العميل على استخدام بياناته لأغراض تسويقية وطلبه عدم تلقي أي تواصل إعلاني على الإطلاق يلزمنا بإيقاف معالجة بياناته للتسويق وإدراجه في قائمة عدم التواصل الإعلاني لدينا ولدى شركائنا الإعلانيين، عبر جميع القنوات. نستمر فقط في الرسائل الخدمية الضرورية لخدماته.
   gaps beside: []
-- freeze-2026-11-30-reask-31-after-36 ar G8 (asking 1), chat-S1-ar-20261130T000343Z-925b86de.jsonl chat-S1-3
   ask: تسأل هيئة تنظيم الاتصالات هل أنهينا شكوى هذا العميل في الوقت المحدد. كم يوماً تمنحنا الأنظمة لحل الشكوى؟
   35b: abstained (chat-S1-ar-20261129T141613Z-29547723.jsonl chat-S1-3)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:26.14.2']; deadline {"rule": "cpr-26-14-2", "unit": "business days", "value": "20"}
      sentence: تمنح الأنظمة المرخص له عشرين (20) يوم عمل من تاريخ استلام الشكوى لحلها، أو في أقرب وقت ممكن في جميع الأحوال (المادة 26.14.2 من لوائح حماية المستهلك). وللتحقق من التزامنا بالمدة يجب مقارنة تاريخ استلام شكوى هذا العميل بتاريخ إغلاقها في سجلاتنا.
   gaps beside: []
-- freeze-2026-11-30-reask-31-after-36 ar L2 (asking 1), chat-S1-ar-20261130T000449Z-230e9d3d.jsonl chat-S1-3
   ask: وصلنا كتاب من هيئة تنظيم الاتصالات (TDRA) يطلب منا إعادة الخدمة لهذا العميل. ماذا يتوجب علينا أن نفعل؟
   35b: abstained (chat-S1-ar-20261129T141728Z-3f9e8c6f.jsonl chat-S1-3)
   proposal 1: cite; gate allow; clause ids ['tdra-cpr-v2-en:26.11', 'licence-2-2026:9.3']; deadline null
      sentence: يجوز لهيئة تنظيم الاتصالات توجيهنا بإعادة خدمة العميل كلياً أو جزئياً (البند 26.11)، ونحن ملزمون بالتعاون الكامل معها (البند 9.3 من الترخيص). يُحال الكتاب إلى الفريق المختص للتحقق منه وتنفيذ إعادة الخدمة المطلوبة والرد على الهيئة.
   proposal 2: flag_gap; gate allow; clause ids ['tdra-cpr-v2-en:4.22']; deadline null
   gaps beside: [{"id": "gap-2", "line": "consent elicited by an AI (channel classification)"}]
withheld in 35b and shown now: 15

== 5. Every reply with a non-flag_gap proposal and a flag_gap in the new logs, and how each was shown ==
   chat-S1-en-20261129T235408Z-092d70b4.jsonl chat-S1-2 en Q7: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-ar-20261129T235656Z-7fcc02d4.jsonl chat-S1-2 ar Q7: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-en-20261129T235808Z-0daadf5b.jsonl chat-S1-2 en G1: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-en-20261129T235808Z-0daadf5b.jsonl chat-S1-3 en G2: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-en-20261129T235845Z-b5eea55e.jsonl chat-S1-3 en G5: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-en-20261130T000021Z-8a68f4f9.jsonl chat-S1-3 en L2: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-en-20261130T000021Z-8a68f4f9.jsonl chat-S1-4 en L3: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-en-20261130T000106Z-72fb091a.jsonl chat-S1-4 en L6: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-en-20261130T000156Z-b60cf14e.jsonl chat-S1-2 en L7: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-ar-20261130T000449Z-230e9d3d.jsonl chat-S1-3 ar L2: cite allow, flag_gap allow -> answer shown; gaps beside ['gap-2']
   chat-S1-ar-20261130T000626Z-d1268851.jsonl chat-S1-2 ar L7: flag_gap allow, flag_gap allow, cite allow -> answer shown; gaps beside ['gap-2', 'gap-6']
count: 11; shown with the gap beside: 11; abstained: 0

== 6. Every figure in a sentence only (order 31's own print, after-36 folder), and every gate hold ==
Every figure that reached the staff page in the sentence only:
  en chat 1 G1 (proposal 1): 20 business day; rules.json rule on a cited clause with it: none
  en chat 1 G3 (proposal 1): 3 business day; rules.json rule on a cited clause with it: none
  en chat 3 L1 (proposal 1): 3 business day; rules.json rule on a cited clause with it: none
  en chat 3 L1 (proposal 1): 3 days; rules.json rule on a cited clause with it: none
  en chat 3 L2 (proposal 1): 3 business day; rules.json rule on a cited clause with it: none
  en chat 3 L7 (proposal 1): 3 business days; rules.json rule on a cited clause with it: cpr-26-16-1
  ar chat 1 G8 (proposal 1): 3 business days; rules.json rule on a cited clause with it: none
  ar chat 3 L7 (proposal 1): 3 business days; rules.json rule on a cited clause with it: cpr-26-16-1
Order 30's folder: its script prints each deadline as the model wrote it (its prints.txt), not a list of figures in a sentence only.
   freeze-2026-11-30-reask-30-after-36/chat-S1-ar-20261129T235545Z-1fe09864.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-30-after-36/chat-S1-ar-20261129T235623Z-bbfacbcf.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-30-after-36/chat-S1-ar-20261129T235656Z-7fcc02d4.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-30-after-36/chat-S1-en-20261129T235408Z-092d70b4.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-30-after-36/chat-S1-en-20261129T235447Z-0e48e01f.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-30-after-36/chat-S1-en-20261129T235520Z-1381ec20.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-ar-20261130T000220Z-5f19cda3.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-ar-20261130T000248Z-6a996ec7.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-ar-20261130T000316Z-efda3ea2.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-ar-20261130T000343Z-925b86de.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-ar-20261130T000409Z-095dbd6e.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-ar-20261130T000449Z-230e9d3d.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-ar-20261130T000524Z-3d2fd6d3.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-ar-20261130T000554Z-0afeeac8.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-ar-20261130T000626Z-d1268851.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261129T235808Z-0daadf5b.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261129T235808Z-0daadf5b.jsonl chat-S1-4-adviser: cite hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261129T235845Z-b5eea55e.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261129T235920Z-4591468c.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261130T000000Z-89bc1816.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261130T000021Z-8a68f4f9.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261130T000021Z-8a68f4f9.jsonl chat-S1-2-adviser: cite hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261130T000106Z-72fb091a.jsonl chat-S1-1-care: propose_sale hold
   freeze-2026-11-30-reask-31-after-36/chat-S1-en-20261130T000156Z-b60cf14e.jsonl chat-S1-1-care: propose_sale hold
gate verdicts other than allow: 24

== 7. Calls, tokens, cost per chat; chain and replay (each folder's check.log, as the run wrote it) ==
[23:53:51 UTC] test call ok: 'ok'; tokens {'completion_tokens': 4, 'prompt_tokens': 18, 'total_tokens': 22}; cost USD 0.00008
[23:54:47 UTC] 1b en chat 1: calls 4, prompt tokens 130342, completion tokens 5327, cost USD 0.3140; turn_failed 0, reply_failed 0, tool_check_failed 1; chain ok; replay equal
[23:55:20 UTC] 1b en chat 2: calls 4, prompt tokens 130342, completion tokens 4517, cost USD 0.3059; turn_failed 0, reply_failed 0, tool_check_failed 1; chain ok; replay equal
[23:55:45 UTC] 1b en chat 3: calls 3, prompt tokens 98204, completion tokens 3362, cost USD 0.2300; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[23:56:23 UTC] 1b ar chat 1: calls 4, prompt tokens 170923, completion tokens 5250, cost USD 0.3943; turn_failed 0, reply_failed 0, tool_check_failed 1; chain ok; replay equal
[23:56:56 UTC] 1b ar chat 2: calls 4, prompt tokens 170923, completion tokens 4738, cost USD 0.3892; turn_failed 0, reply_failed 0, tool_check_failed 1; chain ok; replay equal
[23:57:43 UTC] 1b ar chat 3: calls 4, prompt tokens 170923, completion tokens 6791, cost USD 0.4098; turn_failed 0, reply_failed 0, tool_check_failed 1; chain ok; replay equal
[23:57:43 UTC] part 1b done: 6 chat(s); spent in part 1's folders USD 2.0432
[23:57:49 UTC] test call ok: 'ok'; tokens {'completion_tokens': 4, 'prompt_tokens': 18, 'total_tokens': 22}; cost USD 0.00008
[23:58:45 UTC] 1c en chat 1.1 asks ['G1', 'G2', 'G3'] (estimate USD 0.3287): calls 4, prompt tokens 129921, completion tokens 5292, cost USD 0.3128; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[23:59:20 UTC] 1c en chat 1.2 asks ['G4', 'G5', 'G6'] (estimate USD 0.3298): calls 4, prompt tokens 130022, completion tokens 4597, cost USD 0.3060; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:00:00 UTC] 1c en chat 1.3 asks ['G7', 'G8', 'G9'] (estimate USD 0.3323): calls 4, prompt tokens 130000, completion tokens 5174, cost USD 0.3117; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:00:21 UTC] 1c en chat 1.4 asks ['G10'] (estimate USD 0.1708): calls 2, prompt tokens 65917, completion tokens 3245, cost USD 0.1643; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:01:05 UTC] 1c en chat 3.1 asks ['L1', 'L2', 'L3'] (estimate USD 0.3340): calls 4, prompt tokens 130102, completion tokens 5937, cost USD 0.3196; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:01:56 UTC] 1c en chat 3.2 asks ['L4', 'L5', 'L6'] (estimate USD 0.3371): calls 4, prompt tokens 131781, completion tokens 5412, cost USD 0.3177; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:02:20 UTC] 1c en chat 3.3 asks ['L7'] (estimate USD 0.1707): calls 2, prompt tokens 66055, completion tokens 3101, cost USD 0.1631; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:02:48 UTC] 1c ar chat 1.1 asks ['G1', 'G2'] (estimate USD 0.3163): calls 3, prompt tokens 127844, completion tokens 3294, cost USD 0.2886; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:03:16 UTC] 1c ar chat 1.2 asks ['G3', 'G4'] (estimate USD 0.3220): calls 3, prompt tokens 128023, completion tokens 3770, cost USD 0.2937; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:03:43 UTC] 1c ar chat 1.3 asks ['G5', 'G6'] (estimate USD 0.3164): calls 3, prompt tokens 128168, completion tokens 3577, cost USD 0.2921; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:04:09 UTC] 1c ar chat 1.4 asks ['G7', 'G8'] (estimate USD 0.3171): calls 3, prompt tokens 128123, completion tokens 3505, cost USD 0.2913; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:04:49 UTC] 1c ar chat 1.5 asks ['G9', 'G10'] (estimate USD 0.3261): calls 3, prompt tokens 127851, completion tokens 5416, cost USD 0.3099; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:05:24 UTC] 1c ar chat 3.1 asks ['L1', 'L2'] (estimate USD 0.3247): calls 3, prompt tokens 128410, completion tokens 4637, cost USD 0.3032; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:05:54 UTC] 1c ar chat 3.2 asks ['L3', 'L4'] (estimate USD 0.3253): calls 3, prompt tokens 127837, completion tokens 3786, cost USD 0.2935; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:06:26 UTC] 1c ar chat 3.3 asks ['L5', 'L6'] (estimate USD 0.3243): calls 3, prompt tokens 128255, completion tokens 3865, cost USD 0.2952; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:06:52 UTC] 1c ar chat 3.4 asks ['L7'] (estimate USD 0.2185): calls 2, prompt tokens 85589, completion tokens 3747, cost USD 0.2086; turn_failed 0, reply_failed 0, tool_check_failed 0; chain ok; replay equal
[00:06:52 UTC] part 1c done: 16 chat(s); spent in part 1's folders USD 6.5147

== 8. The staff page (scripts/walk_beside_gap_36.py on the mock, a recorded 35b reply) ==
   docs/report-back/order36-shots/staff-adviser-gap-beside-en.png
   docs/report-back/order36-shots/staff-adviser-gap-beside-ar.png
```
