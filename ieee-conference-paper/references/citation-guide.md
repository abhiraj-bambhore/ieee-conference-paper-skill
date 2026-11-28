# Citation guide (IEEE style via BibTeX)

Use `\bibliographystyle{IEEEtran}` and `\usepackage{cite}`. The numbering follows first appearance in the text, and `cite.sty` collapses ranges such as [3]-[5] automatically. Cite as `\cite{key}` after the word or clause, before the period: "...was proposed~\cite{kumar2023fl}." Several at once: `\cite{a,b,c}`. Write "in [5]" or "Zhang et al. [5]", never "ref. [5]" at the start of a sentence. Refer to references by number, not as "the above paper".

## BibTeX patterns

Conference paper:
```bibtex
@inproceedings{kumar2023fl,
  author    = {A. Kumar and B. Rao and C. Singh},
  title     = {Federated learning for smart-grid anomaly detection},
  booktitle = {Proc. IEEE Int. Conf. Smart Grid Commun. (SmartGridComm)},
  address   = {Glasgow, U.K.},
  year      = {2023},
  pages     = {101--106},
  doi       = {10.1109/XXXXXXX.2023.0000000}
}
```

Journal article:
```bibtex
@article{zhang2022mas,
  author  = {L. Zhang and M. Chen},
  title   = {Multi-agent coordination for peer-to-peer energy trading},
  journal = {IEEE Trans. Smart Grid},
  volume  = {13},
  number  = {4},
  pages   = {3120--3132},
  month   = jul,
  year    = {2022},
  doi     = {10.1109/TSG.2022.0000000}
}
```

arXiv preprint:
```bibtex
@misc{lee2024agents,
  author       = {J. Lee and K. Park},
  title        = {Tool-using language-model agents: A survey},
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
@misc{pecan2020,
  author       = {{Pecan Street Inc.}},
  title        = {Dataport residential energy dataset},
  howpublished = {\url{https://www.pecanstreet.org/dataport/}},
  note         = {Accessed: Jan. 15, 2026}
}
```

Standard:
```bibtex
@misc{ieee1547,
  author       = {{IEEE}},
  title        = {{IEEE} Standard for Interconnection and Interoperability of Distributed Energy Resources},
  howpublished = {IEEE Std 1547-2018},
  year         = {2018}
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
