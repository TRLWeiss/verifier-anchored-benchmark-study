# Third-Party Notices

This repository contains original code, analysis, and manuscript files licensed under the **Apache License 2.0** (see `LICENSE`), together with isolated third-party components and public data references:

1. **Shape Packing Exact Dual-Engine Verifier (`third_party/shape-packing-verifier/`)**
   - Upstream: `https://github.com/targed/shape-packing/tree/847b447baa63a442d9d24d5b909d70f9d343f47d`
   - License: **GNU General Public License v3.0 (GPL-3.0)** — full license text preserved at `third_party/shape-packing-verifier/LICENSE`, provenance at `SOURCE.txt`.
   - Included unmodified solely for independent verification of submitted geometry coordinates.

2. **ALPS-Bench / CANDO Reference**
   - No CANDO source code, benchmark inputs, annotations, or competition predictions are bundled in this repository.
   - Upstream evaluator reference: Masouris, Jing, Chandler, and Jamali-Rad, *CANDO* (`https://arxiv.org/abs/2610.10044`, `https://github.com/Shell-OSS/cando`).

3. **OpenML Benchmarks & DELVE Kinematic Dataset**
   - Task splits and reference evaluation APIs belong to OpenML (`https://www.openml.org/`) and original dataset authors (including the DELVE `kin8nm` dataset description at `https://www.cs.utoronto.ca/~delve/data/kin/desc.html`).

4. **MinMax Arena**
   - Problem definitions, incumbent comparison coordinates (used strictly for offline comparison, never as search initialization), and verification rules belong to MinMax Arena (`https://minmaxarena.com/`) and their respective contributors (`Joost de Winter`, `joegun`).

5. **Public results and comparative data**
   - Original platform result fields, third-party comparison data and the Codabench screenshot are attributed to their respective sources. The Apache notice covers the original contribution only. The earlier 94-tile layout is attributed in `code/shape_packing/prior_94_L_in_L.json`.
