# 8 Dec 2026: Pierfrancesco's answers to the budget questions

Two replies in the CERN-mailbox thread "Questions for Budget" (8 Dec, 10:21 and 10:23), to Dylan's two e-mails of 7 Dec
(09:48 and 14:02). Pierfrancesco is ill (39.5 °C fever) and asks Dylan to take care of the open problems himself.

## Answers

1. **JUNO liquid, fluors.** Asked: does the JUNO liquid we have include the fluors (PPO, bis-MSB)? Answer: **yes**.
   So the poor light seen at n_TOF was not missing fluors. The likely cause stays the reflections at the can walls,
   as we suspected (`liquid/LIQUID_PLAN.md`).
2. **SiPM wall readout cards.** Asked: does he have Ciro's PCB design of the SiPM wall cards? Answer: he does not.
   **Ask Ciro directly.**
3. **Transport by van.** Asked: with an INFN contract, can Dylan rent a van and drive the DREAM DAQ, the chambers and
   the borrowed items CEA → CERN → LNL? Answer: **"in principle yes"**. Nothing on cost or on who pays.
4. **Gas at LNL.** Asked: can LNL order a premix like CERN's Ar/CO₂/iC₄H₁₀ 93/5/2 (~€700 per 50 L, 100 bar bottle at
   CERN)? Are there pressure reducers we can connect to the CEA flow controller? Answers:
   - Pure gases are quite cheap at LNL. **Custom mixtures are usually expensive.** This is consistent with the
     8 Dec cost study (`gas/COST_STUDY.md`): 93/5/2 stays the baseline, Ar/CO₂ 93/7 the cheaper backup.
   - LNL has some pressure reducers. He asks **which one we need: the argon fitting?** (To answer.)
5. **n_TOF mechanics (3D files).** Asked: resend the 30 Mar 2026 WeTransfer (expired). Answer: **he will send it again.**

## To do from it

- Write to Ciro for the SiPM wall card design (schematic + layout).
- Answer the reducer question: the bottle outlet (argon premix → the argon fitting for the bottle's country of
  origin) and the outlet side needed by the CEA flow controller (6 mm tube).
- Wait for the mechanics files; until then the frame's size by tape measure (`mechanics/STAND_REUSE.md`).
- Van: "in principle yes" is enough for the budget line `ship`. Confirm the INFN contract and insurance before booking.
