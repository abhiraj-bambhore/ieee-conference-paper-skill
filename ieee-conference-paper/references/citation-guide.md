# Citation guide (IEEE style via BibTeX)

Use `\bibliographystyle{IEEEtran}` and `\usepackage{cite}`. The numbering follows first appearance in the text, and `cite.sty` collapses ranges such as [3]-[5] automatically. Cite as `\cite{key}` after the word or clause, before the period: "...was proposed~\cite{smith2023edge}." Several at once: `\cite{a,b,c}`. Write "in [5]" or "Zhang et al. [5]", never "ref. [5]" at the start of a sentence. Refer to references by number, not as "the above paper".

## BibTeX patterns

Conference paper:
```bibtex
@inproceedings{smith2023edge,
  author    = {A. Smith and B. Patel and C. Lee},
  title     = {Adaptive caching for low-latency video streaming},
  booktitle = {Proc. IEEE Int. Conf. Commun. (ICC)},
  address   = {Rome, Italy},
  year      = {2023},
  pages     = {101--106},
  doi       = {10.1109/XXXXXXX.2023.0000000}
}
```

Journal article:
```bibtex
@article{chen2022graph,
  author  = {L. Chen and M. Wang},
  title   = {Graph neural networks for urban traffic flow prediction},
  journal = {IEEE Trans. Intell. Transp. Syst.},
  volume  = {23},
  number  = {4},
  pages   = {3120--3132},
  month   = jul,
  year    = {2022},
  doi     = {10.1109/TITS.2022.0000000}
}
```

arXiv preprint:
```bibtex
@misc{lee2024survey,
  author       = {J. Lee and K. Park},
  title        = {Graph-based anomaly detection in sensor networks: A survey},
  howpublished = {arXiv:2401.00000},
  year         = {2024}
}
```

Book:
```bibtex
@book{sutton2018rl,
  author    = {R. S. Sutton and A. G. Barto},
  title     = {Reinforcement Learning: An Introduction},
  edition   = {2nd},
  publisher = {MIT Press},
  address   = {Cambridge, MA, USA},
  year      = {2018}
}
```

Dataset, software or web page:
```bibtex
@misc{uci2020,
  author       = {{UC Irvine Machine Learning Repository}},
  title        = {Benchmark sensor time-series dataset},
  howpublished = {\url{https://archive.ics.uci.edu/}},
  note         = {Accessed: Jan. 15, 2026}
}
```

Standard:
```bibtex
@misc{ieee80211,
  author       = {{IEEE}},
  title        = {{IEEE} Standard for Information Technology---Local and Metropolitan Area Networks},
  howpublished = {IEEE Std 802.11-2020},
  year         = {2020}
}
```

## Rules
- Venue names use IEEE standard abbreviations (Proc., Int., Conf., Trans., Commun., Netw., Syst.).
- Titles in sentence case inside the entry; `IEEEtran.bst` adds the quotes and italics.
- Protect capitalised acronyms with braces: `{LSTM}`, `{IoT}`, `{TCP/IP}`.
- Page ranges use `--`. No `et al.` inside the author field unless the source itself lists it; use full author lists up to six, then IEEE allows "et al."
- Always include a DOI when one exists. Put arXiv ids in `howpublished`, not `url`.
- Avoid self-plagiarising and avoid padding with uncited-in-text entries; every entry must be cited at least once.
- Minimum 15 references for a six-page conference paper; 20-25 is typical.
- Prefer primary sources over blogs. Cite web pages only for datasets, tools, standards or data not published elsewhere.
