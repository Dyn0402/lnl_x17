#!/usr/bin/env python3
"""tau_measure.py -- can LNL measure the X17 lifetime from the shape of its peak? (lnl_x17 task R18, method 1 of
lifetime/X17_LIFETIME_PLAN.md section 7; 2026-12-10)

Asimov test on the reference analysis of the two-arm fit (sim2arm/two_arm_nd.py: horizontal pair, MM 15° + TOF,
1.10 MeV, 1 µA, Li 11 µm, L19 external conversions, the X17 at R(ATOMKI)).  Every X17 lifetime table of run TAU1
(same seeds) goes through the same shapes_nd.collect as the reach fit, so the response, the selection and the per-day
weights are those of the fit.  For each pair of lifetimes (tau_true, tau_test):
    data  = B + S(tau_true)          (Asimov, per live day; B = every prompt background component, fixed)
    model = B + mu * S(tau_test)     (mu >= 0 free: the X17 rate is unknown, so only the SHAPE separates the lifetimes)
    q / day = min_mu  2 sum [ d ln(d / m) - (d - m) ]  over bins of (E_sum, reconstructed opening angle)
and the live days to exclude tau_test at 3 sigma if tau_true is right are 9 / (q / day).  The X17 templates are
binned MC: by default (TM_SPLIT=1) the data's X17 come from one half of the MC and the model's from the other, and the
noise floor (same tau in the two halves) is subtracted.  The same with B = 0 gives
the number of selected X17 pairs needed with no background (nsig_3sigma_noB, the best case; NOT split, so it is
optimistic by the MC noise).
The background is fixed: free background normalisations would cost some sensitivity (not done here).

    TA_CFG=dome300 python lifetime/tau_measure.py            (default; TA_CFG=ogAl300cu12r8m4 for the Al ogive)
Writes lifetime/out/tau_measure_<cfg>.csv.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault('WORK_DATA', '/media/ucla/work')
os.environ.setdefault('LI_UG', '587')
CFG = os.environ.setdefault('TA_CFG', 'dome300')
if CFG == 'dome300':
    os.environ.setdefault('TA_EPC_RUN', 'L19')        # as run_tau_fits.sh: the L19 external conversions (dome300 only)
T_DIR = Path(os.environ['WORK_DATA']) / 'x17_facility_search' / 'sel_tau' / f'asb_{CFG}'
TAUS = ['0', '2', '4.9', '10', '26']
os.environ['TA_X17_TABLE'] = str(T_DIR / f'TAU1_X17_tau0_{CFG}_sel.npz')

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'sim2arm'))
import numpy as np            # noqa: E402
import pandas as pd           # noqa: E402
from scipy.optimize import minimize_scalar   # noqa: E402

import two_arm_nd as TA       # noqa: E402

SN = TA.SN
RESP, LEVEL = 'LNL calibrated', 'MM 15° + TOF'
#: bin widths [MeV, deg].  Default 2 MeV x 5°: with the split check (TM_SPLIT) the days agree within ~20 % for bins of
#: 1-2 MeV x 5-10°; bins of 2.5° are unstable (the 2° peak of the X17 decaying beyond the Cu falls on background bins
#: with no MC), so finer binning needs more background MC.
_BW = [float(x) for x in os.environ.get('TM_BINS', '2 5').split()]
E_EDGES = np.arange(4.0, 30.01, _BW[0])
TH_EDGES = np.arange(90.0, 180.01, _BW[1])
#: TM_SPLIT=1: the MC-noise check.  The X17 of the Asimov data come from one half of the X17 MC and the model's X17 from
#: the other half; q of the same lifetime in the two halves (the noise floor) is subtracted, averaged over both ways.
#: The background is the full sample in both (it is the same under every lifetime hypothesis).
SPLIT = os.environ.get('TM_SPLIT', '1') == '1'


def hist2(ev, m):
    v = ev['v0']
    return np.histogram2d(v['E'][m], v['th'][m], [E_EDGES, TH_EDGES], weights=ev['w'][m])[0].ravel()


def collect(tau):
    """(X17, background, n MC X17) histograms per live day; with TM_SPLIT=1 also the two halves of the MC (even and
    odd table rows, weights x2): ((sA, sB), (bA, bB))."""
    TA.X17_TABLE = str(T_DIR / f'TAU1_X17_tau{tau}_{CFG}_sel.npz')
    TA.set_pair('horiz')
    SN.register_levels()
    ev = SN.collect(CFG, 'asb', 1100.0, RESP, level=LEVEL, I_uA=1.0, live=SN.LIVE_S2, li_ug=TA.LI_UG,
                    erange=(0.0, 60.0))
    sig = ev['comp'] == 'sig'
    out = hist2(ev, sig), hist2(ev, ~sig), int(sig.sum())
    if SPLIT:
        odd = ev['idx'] % 2 == 1
        out += (tuple(2 * hist2(ev, sig & (odd == h)) for h in (False, True)),
                tuple(2 * hist2(ev, ~sig & (odd == h)) for h in (False, True)))
    SN._drop_tables()
    return out


def q_per_day(s_true, s_test, b, b_model=None):
    d = b + s_true
    b = b if b_model is None else b_model
    keep = d > 0

    def q(mu):
        m = b + mu * s_test
        m = np.maximum(m, 1e-12)
        return 2 * np.sum(np.where(keep, d * np.log(np.where(keep, d, 1) / m), 0) - (d - m))
    r = minimize_scalar(q, bounds=(0.0, 20.0), method='bounded')
    return r.fun, r.x


def main():
    S, B, SH, BH = {}, None, {}, None
    for t in TAUS:
        r = collect(t)
        s, b, n = r[:3]
        S[t] = s
        B = b if B is None else B
        if SPLIT:
            SH[t] = r[3]
            BH = r[4] if BH is None else BH
        print(f'tau {t:>4s} ps: X17 {s.sum():.3g} /day in the histogram ({n} MC pairs), background {b.sum():.4g} /day',
              flush=True)
    rows = []
    for tt in TAUS:
        for tx in TAUS:
            if tt == tx:
                continue
            q, mu = q_per_day(S[tt], S[tx], B)
            if SPLIT:     # data from half h, model from the other half, minus the same with tau_test = tau_true
                q = np.mean([q_per_day(SH[tt][h], SH[tx][1 - h], B)[0]
                             - q_per_day(SH[tt][h], SH[tt][1 - h], B)[0] for h in (0, 1)])
            # no background: per selected X17 pair (both templates as shapes)
            p, pt = S[tt] / S[tt].sum(), S[tx] / S[tx].sum()
            k = p > 0
            kl = np.sum(p[k] * np.log(p[k] / np.maximum(pt[k], 1e-12)))
            rows.append(dict(cfg=CFG, tau_true=float(tt), tau_test=float(tx), S_true_per_day=S[tt].sum(),
                             q_per_day=q, mu_best=mu, days_3sigma=9 / q if q > 0 else np.inf,
                             nsig_3sigma_noB=4.5 / kl if kl > 0 else np.inf))
    d = pd.DataFrame(rows)
    out = ROOT / 'lifetime' / 'out' / (f'tau_measure_{CFG}' + ('' if _BW == [2.0, 5.0] and SPLIT else f'_bins{_BW[0]:g}x{_BW[1]:g}' + ('_split' if SPLIT else '')) + '.csv')
    d.to_csv(out, index=False)
    with pd.option_context('display.width', 200, 'display.float_format', '{:.4g}'.format):
        print(d.to_string(index=False))
    print(f'-> {out}')


if __name__ == '__main__':
    main()
