# Verification record

## Independent rational interval replay (bundled)

For the unit-throat $m=4$ ultrastatic generalized Ellis--Bronnikov spacetime ($r(\ell)=(1+\ell^4)^{1/4}$, $E=1$), the bundled script `quadrature.py` evaluates outward-rounded dyadic interval arithmetic on the $2^{-48}$ lattice across both the inner chart ($t=\ell\in[0,1]$) and outer chart ($t=1/\ell\in[0,1]$, covering $\ell\in[1,\infty)$).

Running `python3 -B check_packet.py` and `python3 -OB check_packet.py` from the repository root verifies:

1. `inputs.tsv` contains exactly the four registered `(side, n)` cases (`left`/`right` $\times$ `4096`/`8192`) at the quarter points $p=9483/10000$ and $s=9487/10000$.
2. Every file listed in `MANIFEST.sha256` matches its recorded SHA-256 digest.
3. Table 1 in `paper.tex` (between `% BEGIN_INTERVAL_TABLE` and `% END_INTERVAL_TABLE`) agrees exactly with `certificates/left/certificate.json` and `certificates/right/certificate.json`.
4. All sign assertions hold strictly: both `n=4096` enclosures straddle zero (`undecided`), the `left` `n=8192` upper bound is $-1774277048967201/2^{60} < 0$ (`negative`), and the `right` `n=8192` lower bound is $1714455932428921/2^{60} > 0$ (`positive`).
5. Subprocess replay of `quadrature.py` in the same optimization mode (`-B` or `-OB`) recomputes all four exact rational interval pairs bit-for-bit.

Both scripts avoid bare `assert` statements so that behavior under `python3 -B` and `python3 -OB` is identical.

## Archived Lean 4.35.0 formalization record

Separately from the bundled Python certificates, the uniqueness and simplicity of the root of the physical affine integral $I(b)$ on $D=[0,99/100]$ inside the outer rational bracket $(9481/10000, 9489/10000)$ was checked in Lean 4.35.0.
The checked theorem statement has the form:

```text
∃ r ∈ Set.Ioo (9481/10000 : ℝ) (9489/10000 : ℝ),
  r ∈ Set.Icc (0 : ℝ) (99/100 : ℝ) ∧
  I r = 0 ∧ deriv I r ≠ 0 ∧ ∀ y ∈ Set.Icc (0 : ℝ) (99/100 : ℝ), I y = 0 → y = r
```

and depended only on the three standard axioms `[propext, Classical.choice, Quot.sound]`.

**Remaining gap between the Lean check and the narrower bracket:** The Lean formalization closes the outer bracket $(9481/10000, 9489/10000)$ and global uniqueness/simplicity on $D$. A formal Lean bridge lemma identifying the two-chart rational interval density with the physical affine density is not included; in this release, that identification is proved analytically in Appendix A of `paper.tex` and verified computationally by `check_packet.py` and `quadrature.py`.

## Prior literature check (2026-12-17)

- Verified primary bibliographic records via the arXiv API on 2026-12-17 for Dutta Roy, Aneesh and Kar (`arXiv:1910.08746v3`), Sharma and Ghosh (`Eur. Phys. J. C` 81:1004 (2021), DOI `10.1140/epjc/s10052-021-09789-z`, `arXiv:2111.07329v1`), Lobo, Rodrigues and Róis (`arXiv:2611.24965v1`), and Cunha, Muniz, Borralho and Alencar (`arXiv:2611.19808v1`).
- Checked arXiv submissions from 2026-11-25 through 2026-12-17 for `"Ellis-Bronnikov"` and `"averaged null energy" + wormhole`; no subsequent preprint addressing the non-radial complete affine null-energy sign change as a function of impact parameter $b$ on the $m=4$ generalized Ellis--Bronnikov spacetime was found.
