# Website of the Artificial Cognitive Systems lab

The site at www.artcogsys.com: two plain HTML pages, no framework. `README.md` lists the files and explains how to
change text and refresh the publications. This repository is public: keep private notes, plans and names of unannounced
partners out of it.

## Purpose
Visitors should recognise the lab for its core expertise within a minute. Three audiences: academia, industry, and
government and funders. One story serves all three; there are no separate pages per audience.

- **Headline:** We study intelligence in brains and machines.
- **Mission:** uncover the principles that let brains do so much on so little energy, and use them to build AI that works
  in the real world, sustainably and for the benefit of people and society.
- **Approach:** intelligence as a natural phenomenon, described with dynamical systems. The live pendulum at the top
  shows this; keep it.

## Content decisions
- At most five research themes. A new topic replaces or sharpens something; it does not add a theme.
- Cite only papers that have Marcel van Gerven as an author. Check the author list before adding one.
- Claims must match the paper: read at least the abstract, and say so when a result is a simulation or a benchmark.
- No People page, no news section, no agentic AI for now.
- No open applications: PhD and postdoc candidates go to the Radboud vacancies page. The email address is for partners.
- LinkedIn is the only social channel.
- Software: link to the authors' own repositories, and only to tools of good quality.

## Style
- Plain, short English for a broad audience. No slogans or jargon without explanation.
- Colours follow the house style (the variables at the top of `index.html`), in light and dark.
- No trackers, web fonts or external scripts. Animations pause off-screen and respect reduced motion.
- Theme figures are computed from small simulations in `index.html`, not drawn by hand.

## Check before publishing
- After any change to `index.html`, run `python3 publications.py --offline`: the publications page copies its styles,
  menu and footer.
- Look at both pages at about 375, 768 and 1280 pixels wide, in light and dark: no sideways scrolling, no console errors.
- After a visible change to the top of the page, make a new `preview.png` (1200 x 630), the image for shared links.

## Publishing
- GitHub Pages publishes `main` straight to the live site. Work on a branch, and push to `main` only when asked.
- Keep `CNAME` and `.nojekyll`: without `CNAME` the domain stops working.
- DNS is at Name.com. Keep the TXT record `_github-pages-challenge-artcogsys`: it proves to GitHub that the domain is ours.
