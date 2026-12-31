# PizzaGitHub · Night Shift

Turn your public GitHub projects into a pixel-art pizzeria. Each repository gets a pizza, each table links to a project, and a street cat wanders between orders.

[Use this template](https://github.com/achexus/PizzaGitHub/generate) · [Live demo](https://achexus.github.io/PizzaGitHub/) · [GPL-3.0-only](LICENSE)

[![Night Shift pizzeria](night.gif)](https://achexus.github.io/PizzaGitHub/)

## Set up your own pizzeria

1. Select **Use this template → Create a new repository**. Create a public repository on your account, keep the main branch and choose a name different from your username.
2. In the new repository, open **Settings → Pages** and choose **GitHub Actions** as the source. Enable workflows under **Actions** if prompted.
3. Open **Actions → Night Shift → Run workflow** on main. Wait for the deployment to pass.
4. Copy the HTML from the workflow summary or open **profile.txt** at the root of your published site. Paste it into your profile README. The profile itself is never edited by the workflow.

The checked-in preview and data are demo files. Your Pages build fetches fresh projects and creates its own links. At least one eligible repository with a commit is required. The template repository itself counts if public and eligible.

## Customize

Edit [config.yml](config.yml) and push to main. All settings are public. Keep credentials out of this file.

| Setting | Options |
| --- | --- |
| owner | auto uses the Actions repository owner or the local GitHub origin. A GitHub login also works. |
| restaurant.name | Browser title, up to 48 characters |
| restaurant.theme | classic or ocean |
| cat.enabled | true or false |
| cat.name | Up to 18 characters, used for the tooltip and profile button |
| cat.color | orange, gray or cream |
| pizza.dynamic_size | Set to false for uniform pizza sizes |
| pizza.framework_toppings | Set to false to omit technology toppings |
| pizza.golden_plate | Set to false to use only the regular plates |

Copy the profile block again after changing the cat name or visibility. The scheduled build runs every six hours. Use **Run workflow** to refresh sooner.

## Play

Open index.html and choose **Join**. Press **Order** to reserve a seat. The green arrow marks your character. Click a project name or a served pizza to visit its GitHub repository. Tap Lokum as she walks around the restaurant. One heart appears on the first tap. Every 50 taps adds another, up to five. The count is saved in your browser. The profile’s Pet Lokum button opens the restaurant without counting a pet. The GIF is a silent, noninteractive preview.

Open the site with #join to order or #pantry to see the rankings.

## Surprises during service

The interactive restaurant shuffles seven events on each visit. Watch for dough stuck to the ceiling, a slipping waiter, a stolen topping, a birthday, a candlelit power cut, a food critic and a courier. Each service lasts 16 seconds. Every event plays once before the next shuffle. Disabling the cat removes the topping theft. The exported profile GIF keeps its usual repeatable service loop.

## Project pizzas

Each repository name determines a repeatable topping layout. The menu also pairs recognized frameworks and libraries with ingredients using repository descriptions, topics, README text and selected root dependency files. Pizza size grows with the default branch commit count up to 64 commits.

Plates change from ivory (0 stars) to copper (1–2), jade (3–9) and sapphire (10+). The most starred project gets gold when it has at least one star. Ties go to the project with more commits, then to the first name alphabetically.

## Pantry

Open the bottom-right door. Press Escape or choose **Back to tables** to leave. Public repository totals include commits by all authors on each default branch. Languages come from menu projects. Pushes reflect public events returned by GitHub for the last 30 days.

The board ranks repositories by manual orders. Each repository has its own count, even when two projects serve the same pizza. Older flavor totals are kept separate. Automatic diners and animation exports do not count. Ties are alphabetical. The board refreshes when you enter the pantry.

- Local files and static GitHub Pages use browser storage when available.
- Run **python serve.py** and open http://127.0.0.1:8080 to share a tally across browsers on this computer. The local server stores counts in orders.sqlite3. It does not publish the site.
- For shared online rankings, host the site with a persistent same-origin /api/orders endpoint. GET returns a JSON object mapping repository names to counts. POST accepts a JSON object with a name field and returns updated counts. The local demo has no authentication or abuse controls.

![Pizza menu](menu.png)
![Pantry](depo.png)

## Recipes

C# makes Pesto, Python makes Margherita, HTML makes Bianca, C makes Diavola and SystemVerilog makes Funghi. Language byte shares set the sauce proportions. Each star adds chili flakes, each language adds basil, and every 50 kB adds oregano. Chili and oregano are capped at six pinches each.

## Rebuild with Python 3.12

    python -m pip install -r requirements.txt
    playwright install chromium
    python fetch.py
    python check_menu.py
    python build.py

Edit template.html before rebuilding. To publish the static version, select GitHub Actions as the Pages source and run the Night Shift workflow.


## Automatic updates

Once this project is on the default branch of a GitHub repository with Actions enabled and Pages configured for GitHub Actions, Night Shift is scheduled for 00:17, 06:17, 12:17 and 18:17 UTC. Run it manually for an immediate rebuild. The workflow uses the built-in GitHub token. No AI service or AI key is required.

Each run reads the public repositories owned by the configured account. The menu excludes forks, archived repositories, the profile repository and repositories with no commits. Projects without detected languages serve Focaccia. See catalog.py for language recipes, project questions and jokes. Summaries use metadata and the opening lines of README.md on the default branch. Text selection is heuristic and does not translate arbitrary languages. Missing README files fall back to available metadata.

- NEW marks repositories created within 14 days of the refresh.
- Chef’s Special marks the most recently pushed menu project.
- House Favorite marks all projects tied for the most stars above zero.
- Best Seller marks each most-ordered repository in the current order tally. Static Pages uses the visitor’s browser tally.

The animation features up to four recent projects. The interactive restaurant cycles through the full menu. The pantry shows the five most ordered repositories. The workflow tests the menu, builds the site and publishes a Pages artifact. It does not commit generated files back to Git or sync local copies. Failed builds skip deployment. A profile GIF must point at the published Pages night.gif URL to follow scheduled updates.

## Profile receipt

Each of the four featured project names has its own link. The row images and their matching redirects in orders/ are generated from the same projects. The highlight and table pointer follow the newest plate on a 64-second loop. GitHub can load or cache the images independently, so the timing may drift after a pause. The menu heading opens all projects.

## Contributing

Edit template.html for the restaurant, catalog.py for recipes and profile_snippet.py for the profile block. Run the rebuild steps above before opening a pull request. If local API requests hit a rate limit, fetch.py accepts GH_TOKEN from the environment. Actions supplies its own token.

## License

Copyright (C) achexus. PizzaGitHub is distributed under the [GNU General Public License version 3 only](LICENSE).
