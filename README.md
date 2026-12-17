# Sign change of the affine null-energy integral across a quartic wormhole throat

In the $m=4$ ultrastatic generalized Ellis--Bronnikov spacetime with unit throat radius, $r(\ell)=(1+\ell^4)^{1/4}$, we study the complete affine null-energy integral of the total stress tensor,
\[
I(b) = 8\pi \int_{-\infty}^{\infty} T_{\mu\nu} k^\mu k^\nu \, d\lambda,
\]
along equatorial null geodesics crossing the throat with conserved energy $E=1$ and impact parameter $b = |L|/E$ in the closed interval $D = [0, 99/100]$.

- **Main result ([paper.pdf](paper.pdf), Theorem 1):** $I$ is continuous and strictly increasing on $D$, with $I'_+(0)=0$ and $I'(b)>0$ for $0<b\le 99/100$. It has a unique simple zero $\beta \in D$ satisfying
  \[
  \frac{9483}{10000} < \beta < \frac{9487}{10000}.
  \]
  Thus $I(b) < 0$ on $[0,\beta)$, $I(\beta)=0$, and $I(b)>0$ on $(\beta, 99/100]$: the rays in $D$ whose complete affine null-energy integral is negative are precisely those with $0 \le b < \beta$.
- **Machine-readable scope:** [claims.json](claims.json) and [VERIFICATION-RECORD.md](VERIFICATION-RECORD.md).

## What is not claimed

- Whether rays on the positive side ($b > \beta$) are achronal is not addressed.
- No claim is made about the sign, root count, or simplicity of $I(b)$ outside $D = [0, 99/100]$ (including $b \uparrow 1$ and turning rays $b > 1$).
- Other throat exponents $m \neq 4$ and non-ultrastatic metrics are outside the scope of this release.

## Reproduction

Copy or clone this repository and run the checker with Python 3.9+ (standard library only):

```sh
python3 -B check_packet.py
python3 -OB check_packet.py
```

Both commands verify `inputs.tsv`, all file SHA-256 digests in `MANIFEST.sha256`, exact agreement between Table 1 of `paper.tex` and `certificates/{left,right}/certificate.json`, strict sign conditions, and a full from-scratch replay of `quadrature.py` for all four `(side, n)` cases (`n = 4096` and `n = 8192` cells per chart on the $2^{-48}$ dyadic lattice).

Expected final line (exit code `0`):

```text
PASS: both certificates and all four published enclosures
```

**Negative controls:** To test failure paths on a temporary copy, delete a row from `inputs.tsv`, duplicate a row, or change the upper bound of the `9483/10000`, `n=8192` row in `paper.tex` to `0`. Both commands exit with status `1` and print a `REJECT` diagnostic to stderr.

## AI assistance and responsibility

This release is a preprint. AI systems assisted with literature searches, formalization and verification checks, independent replay scripts, and drafting of the prose and LaTeX source. Tatsuhiko Takimoto reviewed the claims, scope, and verified outputs and takes full responsibility for the work.

## Acknowledgments

This work builds on the pointwise NEC expressions for $m=4$ generalized Ellis--Bronnikov wormholes in Sharma and Ghosh (`Eur. Phys. J. C` 81:1004, 2021), the radial matter-splitting analysis of Dutta Roy, Aneesh and Kar (`arXiv:1910.08746v3`), the general ultrastatic radial negativity theorem of Lobo, Rodrigues and Róis (`arXiv:2611.24965v1`), and the multi-throat volume-integral analysis of Cunha, Muniz, Borralho and Alencar (`arXiv:2611.19808v1`).

## License

- Code (`*.py` and `.github/workflows/check.yml`): Apache-2.0 ([Apache-2.0.txt](Apache-2.0.txt))
- Article, text, certificates, and metadata (`paper.tex`, `paper.pdf`, `*.md`, `*.json`, `*.tsv`): CC BY 4.0 ([CC-BY-4.0.txt](CC-BY-4.0.txt))

## Contact

Tatsuhiko Takimoto — `research@tatsuhikotakimoto.com` or GitHub Issues on this repository.
