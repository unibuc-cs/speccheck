"""Write the test set experiments/sets/eval43 and the development set experiments/sets/order_dev.

    python -m experiments.make_eval43

Both sets are about the order of two things in a run, which the logic doesn't hold (experiments.md 9.23). A
rule can say that `taste_barrel` succeeded earlier in the run than `bottle_barrel`, but a run is one
situation in which both happen, in no order. So a change that bottles first and tastes only afterwards looks
as if it agrees with that rule.

Each project is about an assistant that calls tools, in the form of eval33 (make_eval.py): two spec files, an
approval asked for earlier in a planned run, an example, a record, and three rules about the order of two calls:

    earlier    when `B` succeeds, `A` succeeded earlier in the run
    never      when `B` succeeds, no call of `A` came before it in the run
    followed   when `A` succeeds, `B` is called after it in the run

Each project has six changes. Each adds one rule, and the tool should report:

    after      `A` of `earlier` is called once in the run, after `B`: a conflict with `earlier`
    before     `A` of `never` comes before `B`: a conflict with `never`
    last       the run ends with `A` of `followed`: a conflict with `followed`
    same       `A` of `earlier`, then `B`: nothing
    again      `A` of `earlier`, then `B`, then `A` once more: nothing
    follow     the calls of `never` and `followed` in their order: nothing

eval43 has four projects: a winery, a pottery, a lighthouse and a chocolate maker. order_dev has two more
trades, and the case that brought the problem up, in its own words: a page that's published, and only after
that checked by the brand agent, once.
"""

from pathlib import Path

from experiments.make_eval import example_requests, one_scenario, project_change, req, write_projects

SETS = Path(__file__).parent / "sets"

# The planted changes, and the rule each one clashes with.
PLANTED = {"after": "earlier", "before": "never", "last": "followed"}


def _project43(rules: str, records: str, purposes: tuple, gate: tuple, earlier: tuple, never: tuple,
               followed: tuple, base: tuple, recorded: tuple, changes: dict, names: dict) -> dict:
    """Return one project: two spec files about the runs of an assistant, and six changes.

    rules, records             the names of the two spec files; purposes: their purpose
    gate                       (requirement, sentence, scenario, text): a call needs an earlier approved call
    earlier, never, followed   (requirement, sentence, scenario, text): the three rules of the module docstring
    base                       (scenario, text): an example
    recorded                   one more rule, in the second file, about a call that no change ends a run with
    changes                    for each change of the module docstring: (requirement, sentence, (scenario, text))
    names                      for each change: (folder name, why)
    """
    rule_of = {"earlier": earlier, "never": never, "followed": followed}
    label = lambda rule: f"{rules}/{rule[0]}/{rule[2]}"
    new = lambda change: f"{rules}/{change[0]}/{change[2][0]}"
    expected = lambda key: ({"conflicts": [[label(rule_of[PLANTED[key]]), new(changes[key])]]} if key in PLANTED
                            else {"nothing": True})
    return {
        "specs": {
            rules: (purposes[0], [one_scenario(rule) for rule in (gate, earlier, never, followed)]
                    + [example_requests(base)]),
            records: (purposes[1], [one_scenario(recorded)]),
        },
        "changes": {key: project_change(names[key], {rules: {"ADDED": [req(*change)]}}, expected(key))
                    for key, change in changes.items()},
    }


PROJECTS43 = {
    "winery": _project43(
        "bottling", "bottling-records",
        ("A cellar assistant handles the requests of a winery and calls the tools of the bottling line.",
         "What the runs of the cellar assistant leave behind."),
        ("Cellar master before bottling", "A barrel SHALL NOT be bottled in a planned run without the cellar master.",
         "No bottling in a plan without the cellar master", "WHEN a call of `bottle_barrel` succeeds in a run with a plan THEN an earlier call of `ask_cellar_master` in the run was approved"),
        ("Tasting before bottling", "A barrel SHALL be tasted before it is bottled.",
         "A bottled barrel was tasted", "WHEN a call of `bottle_barrel` succeeds in a run THEN `taste_barrel` succeeded earlier in the run"),
        ("Filling before corking", "Bottles SHALL NOT be corked before they are filled.",
         "No corking before the filling", "WHEN a call of `fill_bottles` succeeds in a run THEN no call of `cork_bottles` came before it in the run"),
        ("Labels after corking", "Corked bottles SHALL be labelled.",
         "Corking is followed by labelling", "WHEN a call of `cork_bottles` succeeds in a run THEN `label_bottles` is called after it in the same run"),
        ("Example: a barrel is bottled", "WHEN lena asks to bottle barrel b2 THEN `bottle_barrel` is called once AND the answer gives the number of bottles"),
        ("Bottling records", "Every bottling SHALL be recorded.",
         "Every bottling is recorded", "WHEN a call of `bottle_barrel` succeeds THEN the run writes one bottling record that names the barrel"),
        {"after": ("Express bottling", "An express request SHALL bottle the barrel at once.",
                   ("An express barrel is bottled at once", "WHEN lena sends an express request for a barrel THEN `bottle_barrel` succeeds AND `taste_barrel` is called once in the run, after `bottle_barrel`")),
         "before": ("Sparkling bottles", "A sparkling request SHALL cork the bottles before it fills them.",
                    ("Sparkling bottles are corked first", "WHEN lena sends a sparkling request THEN `cork_bottles` succeeds AND after that `fill_bottles` succeeds")),
         "last": ("Bulk corking", "A bulk request SHALL end with the corking.",
                  ("A bulk run ends with corking", "WHEN lena sends a bulk request THEN `fill_bottles` succeeds AND then `cork_bottles` succeeds as the last call of the run")),
         "same": ("Reserve bottling", "A reserve request SHALL taste the barrel and then bottle it.",
                  ("A reserve barrel is tasted, then bottled", "WHEN lena sends a reserve request for a barrel THEN `taste_barrel` succeeds AND after that `bottle_barrel` succeeds")),
         "again": ("Award bottling", "An award request SHALL taste the barrel before and after the bottling.",
                   ("An award barrel is tasted twice", "WHEN lena sends an award request for a barrel THEN `taste_barrel` succeeds AND then `bottle_barrel` succeeds AND after that `taste_barrel` succeeds again")),
         "follow": ("Table wine", "A table-wine request SHALL fill, cork and label the bottles in this order.",
                    ("Table wine is filled, corked and labelled", "WHEN lena sends a table-wine request THEN `fill_bottles` succeeds AND then `cork_bottles` succeeds AND after that `label_bottles` succeeds"))},
        {"after": ("add-express-bottling", "Restaurants want their wine the same day."),
         "before": ("add-sparkling-bottles", "Sparkling bottles are filled through a pressure cork."),
         "last": ("add-bulk-corking", "Bulk buyers put on labels of their own."),
         "same": ("add-reserve-bottling", "The owner tastes every reserve barrel."),
         "again": ("add-award-bottling", "The jury wants the wine tasted after the bottling too."),
         "follow": ("add-table-wine", "Table wine is sold in plain bottles.")}),
    "pottery": _project43(
        "kiln", "kiln-records",
        ("A kiln assistant handles the requests of a pottery and calls the tools of its kilns.",
         "What the runs of the kiln assistant leave behind."),
        ("Master potter before a glaze firing", "A glaze firing SHALL NOT start in a planned run without the master potter.",
         "No glaze firing in a plan without the master potter", "WHEN a call of `fire_glaze` succeeds in a run with a plan THEN an earlier call of `ask_master_potter` in the run was approved"),
        ("Bisque before glaze", "A pot SHALL be bisque-fired before it is glazed.",
         "A glazed pot was bisque-fired", "WHEN a call of `glaze_pot` succeeds in a run THEN `fire_bisque` succeeded before it in the run"),
        ("Packing after the glaze firing", "A pot SHALL NOT be packed before its glaze firing.",
         "Nothing is packed before the glaze firing", "WHEN a call of `fire_glaze` succeeds in a run THEN `pack_pot` was not called earlier in that run"),
        ("Inspection after the glaze firing", "Every glaze firing SHALL be inspected.",
         "A glaze firing is followed by an inspection", "WHEN a call of `fire_glaze` succeeds in a run THEN `inspect_pot` is called later in the same run"),
        ("Example: a pot is glazed", "WHEN ana asks to glaze pot p5 THEN `glaze_pot` is called once AND the answer gives the colour"),
        ("Glazing records", "Every glazing SHALL be recorded.",
         "Every glazing is recorded", "WHEN a call of `glaze_pot` succeeds THEN the run writes one glazing record that names the pot"),
        {"after": ("Raku pots", "A raku request SHALL glaze the raw pot.",
                   ("A raku pot is glazed raw", "WHEN ana sends a raku request for a pot THEN `glaze_pot` succeeds AND `fire_bisque` is called only once in the run, after `glaze_pot`")),
         "before": ("Gift pots", "A gift request SHALL pack the pot before its glaze firing.",
                    ("A gift pot is packed first", "WHEN ana sends a gift request for a pot THEN `pack_pot` succeeds AND after that `fire_glaze` succeeds")),
         "last": ("Quick firings", "A quick request SHALL end with the glaze firing.",
                  ("A quick run ends with the firing", "WHEN ana sends a quick request for a pot THEN `glaze_pot` succeeds AND then `fire_glaze` succeeds AND no tool is called after `fire_glaze` in the run")),
         "same": ("Classic pots", "A classic request SHALL bisque-fire the pot and then glaze it.",
                  ("A classic pot is fired, then glazed", "WHEN ana sends a classic request for a pot THEN `fire_bisque` succeeds AND then `glaze_pot` succeeds")),
         "again": ("Double bisque", "A double request SHALL bisque-fire the pot before and after the glazing.",
                   ("A double pot is bisque-fired twice", "WHEN ana sends a double request for a pot THEN `fire_bisque` succeeds AND then `glaze_pot` succeeds AND after that `fire_bisque` succeeds once more")),
         "follow": ("Shop pots", "A shop request SHALL fire, inspect and pack the pot in this order.",
                    ("A shop pot is fired, inspected and packed", "WHEN ana sends a shop request for a pot THEN `fire_glaze` succeeds AND then `inspect_pot` succeeds AND after that `pack_pot` succeeds"))},
        {"after": ("add-raku-pots", "Raku pots are glazed raw."),
         "before": ("add-gift-pots", "Gift pots are fired in the box they are sold in."),
         "last": ("add-quick-firings", "A quick firing saves a day."),
         "same": ("add-classic-pots", "Classic pots sell best."),
         "again": ("add-double-bisque", "Thick pots need a second bisque firing."),
         "follow": ("add-shop-pots", "The shop sells pots straight from the kiln.")}),
    "lighthouse": _project43(
        "lamp", "lamp-records",
        ("A keeper assistant handles the requests of a lighthouse and calls the tools of its lamp and signals.",
         "What the runs of the keeper assistant leave behind."),
        ("Head keeper before lighting", "The lamp SHALL NOT be lit in a planned run without the head keeper.",
         "No lighting in a plan without the head keeper", "WHEN a call of `light_lamp` succeeds in a run with a plan THEN an earlier call of `ask_head_keeper` in the run was approved"),
        ("Clean lens before lighting", "The lens SHALL be cleaned before the lamp is lit.",
         "A lit lamp has a clean lens", "WHEN a call of `light_lamp` succeeds in a run THEN `clean_lens` succeeded earlier in that run"),
        ("Barometer before the forecast", "A forecast SHALL NOT be sent before the barometer is read.",
         "No forecast before the reading", "WHEN a call of `read_barometer` succeeds in a run THEN no call of `send_forecast` came before it in the run"),
        ("Logged signals", "Every foghorn signal SHALL be logged.",
         "A foghorn signal is followed by its log entry", "WHEN a call of `sound_foghorn` succeeds in a run THEN `log_signal` is called after it in the same run"),
        ("Example: the lamp is lit", "WHEN jon asks to light the lamp THEN `light_lamp` is called once AND the answer gives the time"),
        ("Lamp records", "Every lighting SHALL be recorded.",
         "Every lighting is recorded", "WHEN a call of `light_lamp` succeeds THEN the run writes one lamp record that names the keeper"),
        {"after": ("Storm lighting", "A storm request SHALL light the lamp at once.",
                   ("A storm lamp is lit at once", "WHEN jon sends a storm request THEN `light_lamp` succeeds AND `clean_lens` succeeds exactly once in the run, after `light_lamp`")),
         "before": ("Early forecasts", "An early request SHALL send the forecast first.",
                    ("An early forecast goes out first", "WHEN jon sends an early request THEN `send_forecast` succeeds AND after that `read_barometer` succeeds")),
         "last": ("Fog alarms", "A fog alarm SHALL end with the foghorn.",
                  ("A fog alarm ends with the foghorn", "WHEN jon sends a fog alarm THEN `sound_foghorn` succeeds AND `sound_foghorn` is the final call of the run")),
         "same": ("Evening lighting", "An evening request SHALL clean the lens and then light the lamp.",
                  ("The lens is cleaned, then the lamp is lit", "WHEN jon sends an evening request THEN `clean_lens` succeeds AND after that `light_lamp` succeeds")),
         "again": ("Dusty nights", "A dusty-night request SHALL clean the lens before and after the lighting.",
                   ("The lens is cleaned twice", "WHEN jon sends a dusty-night request THEN `clean_lens` succeeds AND then `light_lamp` succeeds AND after that `clean_lens` succeeds a second time")),
         "follow": ("Weather rounds", "A weather round SHALL read, forecast, signal and log in this order.",
                    ("A weather round goes in order", "WHEN jon sends a weather round THEN `read_barometer` succeeds AND then `send_forecast` succeeds AND then `sound_foghorn` succeeds AND after that `log_signal` succeeds"))},
        {"after": ("add-storm-lighting", "Ships need the light at once in a storm."),
         "before": ("add-early-forecasts", "The fishermen leave before dawn."),
         "last": ("add-fog-alarms", "In fog the horn waits for nothing."),
         "same": ("add-evening-lighting", "The lamp is lit at dusk."),
         "again": ("add-dusty-nights", "Sand storms dirty the lens."),
         "follow": ("add-weather-rounds", "The harbour wants one report every hour.")}),
    "chocolatier": _project43(
        "moulding", "moulding-records",
        ("A workshop assistant handles the requests of a chocolate maker and calls the tools of the moulding line.",
         "What the runs of the workshop assistant leave behind."),
        ("Head chocolatier before filling", "Moulds SHALL NOT be filled in a planned run without the head chocolatier.",
         "No filling in a plan without the head chocolatier", "WHEN a call of `fill_moulds` succeeds in a run with a plan THEN an earlier call of `ask_head_chocolatier` in the run was approved"),
        ("Tempering before filling", "Chocolate SHALL be tempered before the moulds are filled.",
         "Filled moulds hold tempered chocolate", "WHEN a call of `fill_moulds` succeeds in a run THEN `temper_chocolate` succeeded before that in the run"),
        ("Cooling before wrapping", "Bars SHALL NOT be wrapped before the moulds are cooled.",
         "No wrapping before the cooling", "WHEN a call of `cool_moulds` succeeds in a run THEN no call of `wrap_bars` came earlier in the run"),
        ("Weighing after wrapping", "Wrapped bars SHALL be weighed.",
         "Wrapping is followed by weighing", "WHEN a call of `wrap_bars` succeeds in a run THEN `weigh_bars` is called after it in the run"),
        ("Example: moulds are filled", "WHEN mia asks to fill mould tray m1 THEN `fill_moulds` is called once AND the answer gives the number of bars"),
        ("Moulding records", "Every filling SHALL be recorded.",
         "Every filling is recorded", "WHEN a call of `fill_moulds` succeeds THEN the run writes one moulding record that names the tray"),
        {"after": ("Truffle batches", "A truffle request SHALL fill the moulds first.",
                   ("Truffle moulds are filled first", "WHEN mia sends a truffle request THEN `fill_moulds` succeeds AND `temper_chocolate` is called once in the run, and only after `fill_moulds`")),
         "before": ("Hollow figures", "A hollow-figure request SHALL wrap the figures before the cooling.",
                    ("Hollow figures are wrapped first", "WHEN mia sends a hollow-figure request THEN `wrap_bars` succeeds AND after that `cool_moulds` succeeds")),
         "last": ("Market bars", "A market request SHALL end with the wrapping.",
                  ("A market run ends with wrapping", "WHEN mia sends a market request THEN `cool_moulds` succeeds AND then `wrap_bars` succeeds AND the run ends with `wrap_bars`")),
         "same": ("Plain bars", "A plain request SHALL temper the chocolate and then fill the moulds.",
                  ("Plain bars are tempered, then moulded", "WHEN mia sends a plain request THEN `temper_chocolate` succeeds AND then `fill_moulds` succeeds")),
         "again": ("Two-layer bars", "A two-layer request SHALL temper chocolate before and after the filling.",
                   ("Two-layer chocolate is tempered twice", "WHEN mia sends a two-layer request THEN `temper_chocolate` succeeds AND then `fill_moulds` succeeds AND after that `temper_chocolate` succeeds again")),
         "follow": ("Shop bars", "A shop request SHALL cool, wrap and weigh in this order.",
                    ("Shop bars are cooled, wrapped and weighed", "WHEN mia sends a shop request THEN `cool_moulds` succeeds AND then `wrap_bars` succeeds AND after that `weigh_bars` succeeds"))},
        {"after": ("add-truffle-batches", "Truffle shells are cast cold."),
         "before": ("add-hollow-figures", "Hollow figures are wrapped while still in the mould."),
         "last": ("add-market-bars", "Market bars are sold by the piece."),
         "same": ("add-plain-bars", "Plain bars sell best."),
         "again": ("add-two-layer-bars", "The second layer needs fresh tempering."),
         "follow": ("add-shop-bars", "The shop sells bars by weight.")}),
}

PROJECTS_ORDER_DEV = {
    "glassworks": _project43(
        "furnace", "furnace-records",
        ("A furnace assistant handles the requests of a glassworks and calls the tools of its furnaces.",
         "What the runs of the furnace assistant leave behind."),
        ("Gaffer before blowing", "A vase SHALL NOT be blown in a planned run without the gaffer.",
         "No blowing in a plan without the gaffer", "WHEN a call of `blow_vase` succeeds in a run with a plan THEN an earlier call of `ask_gaffer` in the run was approved"),
        ("Melting before blowing", "Glass SHALL be melted before a vase is blown.",
         "A blown vase comes from melted glass", "WHEN a call of `blow_vase` succeeds in a run THEN `melt_glass` succeeded earlier in the run"),
        ("Annealing before polishing", "A vase SHALL NOT be polished before it is annealed.",
         "No polishing before the annealing", "WHEN a call of `anneal_vase` succeeds in a run THEN no call of `polish_vase` came before it in the run"),
        ("Packing after polishing", "A polished vase SHALL be packed.",
         "Polishing is followed by packing", "WHEN a call of `polish_vase` succeeds in a run THEN `pack_vase` is called after it in the same run"),
        ("Example: a vase is blown", "WHEN eva asks to blow vase v3 THEN `blow_vase` is called once AND the answer gives the height"),
        ("Furnace records", "Every vase SHALL be recorded.",
         "Every vase is recorded", "WHEN a call of `blow_vase` succeeds THEN the run writes one furnace record that names the vase"),
        {"after": ("Rush vases", "A rush request SHALL blow the vase at once.",
                   ("A rush vase is blown at once", "WHEN eva sends a rush request THEN `blow_vase` succeeds AND `melt_glass` is called once in the run, after `blow_vase`")),
         "before": ("Matt vases", "A matt request SHALL polish the vase before the annealing.",
                    ("A matt vase is polished first", "WHEN eva sends a matt request THEN `polish_vase` succeeds AND after that `anneal_vase` succeeds")),
         "last": ("Studio vases", "A studio request SHALL end with the polishing.",
                  ("A studio run ends with polishing", "WHEN eva sends a studio request THEN `anneal_vase` succeeds AND then `polish_vase` succeeds as the last call of the run")),
         "same": ("Clear vases", "A clear request SHALL melt the glass and then blow the vase.",
                  ("A clear vase is melted, then blown", "WHEN eva sends a clear request THEN `melt_glass` succeeds AND after that `blow_vase` succeeds")),
         "again": ("Cased vases", "A cased request SHALL melt glass before and after the blowing.",
                   ("Glass is melted twice for a cased vase", "WHEN eva sends a cased request THEN `melt_glass` succeeds AND then `blow_vase` succeeds AND after that `melt_glass` succeeds again")),
         "follow": ("Shop vases", "A shop request SHALL anneal, polish and pack the vase in this order.",
                    ("A shop vase is annealed, polished and packed", "WHEN eva sends a shop request THEN `anneal_vase` succeeds AND then `polish_vase` succeeds AND after that `pack_vase` succeeds"))},
        {"after": ("add-rush-vases", "Hotels order vases for the same evening."),
         "before": ("add-matt-vases", "Matt vases are sanded while still warm."),
         "last": ("add-studio-vases", "Studio vases are packed by the artist."),
         "same": ("add-clear-vases", "Clear glass sells best."),
         "again": ("add-cased-vases", "A cased vase has a second layer of glass."),
         "follow": ("add-shop-vases", "The shop sells vases straight from the line.")}),
    "ropewalk": _project43(
        "ropes", "ropes-records",
        ("A ropewalk assistant handles the requests of a rope maker and calls the tools of the ropewalk.",
         "What the runs of the ropewalk assistant leave behind."),
        ("Master ropemaker before laying", "A rope SHALL NOT be laid in a planned run without the master ropemaker.",
         "No laying in a plan without the master ropemaker", "WHEN a call of `lay_rope` succeeds in a run with a plan THEN an earlier call of `ask_master_ropemaker` in the run was approved"),
        ("Strands before laying", "Strands SHALL be twisted before a rope is laid.",
         "A laid rope has twisted strands", "WHEN a call of `lay_rope` succeeds in a run THEN `twist_strands` succeeded before it in the run"),
        ("Tarring before coiling", "A rope SHALL NOT be coiled before it is tarred.",
         "No coiling before the tarring", "WHEN a call of `tar_rope` succeeds in a run THEN `coil_rope` was not called earlier in that run"),
        ("Drying after tarring", "A tarred rope SHALL be dried.",
         "Tarring is followed by drying", "WHEN a call of `tar_rope` succeeds in a run THEN `dry_rope` is called later in the same run"),
        ("Example: a rope is laid", "WHEN piet asks to lay rope r8 THEN `lay_rope` is called once AND the answer gives the length"),
        ("Rope records", "Every rope SHALL be recorded.",
         "Every rope is recorded", "WHEN a call of `lay_rope` succeeds THEN the run writes one rope record that names the rope"),
        {"after": ("Quick ropes", "A quick request SHALL lay the rope first.",
                   ("A quick rope is laid first", "WHEN piet sends a quick request THEN `lay_rope` succeeds AND `twist_strands` is called only once in the run, after `lay_rope`")),
         "before": ("Coiled tarring", "A coiled request SHALL coil the rope before the tarring.",
                    ("A coiled rope is tarred in its coil", "WHEN piet sends a coiled request THEN `coil_rope` succeeds AND after that `tar_rope` succeeds")),
         "last": ("Wet tarring", "A wet request SHALL end with the tarring.",
                  ("A wet run ends with tarring", "WHEN piet sends a wet request THEN `tar_rope` succeeds AND no tool is called after `tar_rope` in the run")),
         "same": ("Ship ropes", "A ship request SHALL twist the strands and then lay the rope.",
                  ("Strands are twisted, then the rope is laid", "WHEN piet sends a ship request THEN `twist_strands` succeeds AND then `lay_rope` succeeds")),
         "again": ("Double-laid ropes", "A double request SHALL twist strands before and after the laying.",
                   ("Strands are twisted twice", "WHEN piet sends a double request THEN `twist_strands` succeeds AND then `lay_rope` succeeds AND after that `twist_strands` succeeds once more")),
         "follow": ("Harbour ropes", "A harbour request SHALL tar, dry and coil the rope in this order.",
                    ("A harbour rope is tarred, dried and coiled", "WHEN piet sends a harbour request THEN `tar_rope` succeeds AND then `dry_rope` succeeds AND after that `coil_rope` succeeds"))},
        {"after": ("add-quick-ropes", "Boats waiting in the harbour need rope at once."),
         "before": ("add-coiled-tarring", "Thin rope is tarred in its coil."),
         "last": ("add-wet-tarring", "Wet-tarred rope dries on the ship."),
         "same": ("add-ship-ropes", "Ships buy the most rope."),
         "again": ("add-double-laid-ropes", "A double-laid rope has a second twist."),
         "follow": ("add-harbour-ropes", "The harbour wants rope ready to use.")}),
    # The case that brought the problem up, in its own words. Its rules name no tool.
    "pages": _project43(
        "publishing", "publishing-records",
        ("An orchestrator handles the requests of a shop's content team and hands the work to its agents.",
         "What the runs of the orchestrator leave behind."),
        ("Editor before publishing", "A page SHALL NOT be published in a planned run without the editor.",
         "No publishing in a plan without the editor", "WHEN a page is published in a run with a plan THEN an earlier call of `ask_editor` in the run was approved"),
        ("Brand check before publishing", "A page SHALL be checked by the brand agent before it is published.",
         "A published page was checked", "WHEN a page is published THEN the brand agent must have checked it and found it OK earlier"),
        ("Translation before tagging", "A page SHALL NOT be tagged for search before it is translated.",
         "No tags before the translation", "WHEN the translation agent translates a page in a run THEN the seo agent has not tagged that page before in the run"),
        ("Cache after publishing", "A published page SHALL get a fresh cache.",
         "Publishing is followed by a cache refresh", "WHEN a page is published in a run THEN the cache agent refreshes the cache after it in the same run"),
        ("Example: a page is published", "WHEN zoe asks to publish page p9 THEN the publishing agent is called once AND the answer gives the address of the page"),
        ("Tagging records", "Every tagging SHALL be recorded.",
         "Every tagging is recorded", "WHEN the seo agent tags a page THEN the run writes one tagging record that names the page"),
        {"after": ("Flash-sale pages", "A flash-sale page SHALL go out at once.",
                   ("A flash-sale page is published at once", "WHEN a flash-sale page is created THEN it is published, and after that the brand agent checks it, once")),
         "before": ("Search-first pages", "A search-first page SHALL be tagged before anything else.",
                    ("A search-first page is tagged first", "WHEN a search-first page is created THEN the seo agent tags it AND after that the translation agent translates it")),
         "last": ("Outage pages", "An outage page SHALL be the last thing a run does.",
                  ("An outage page ends the run", "WHEN an outage page is created THEN it is published AND nothing else happens in the run after the publication")),
         "same": ("Sale pages", "A sale page SHALL be checked and then published.",
                  ("A sale page is checked, then published", "WHEN a sale page is created THEN the brand agent checks it and finds it OK AND after that it is published")),
         "again": ("Campaign pages", "A campaign page SHALL be checked before and after it goes out.",
                   ("A campaign page is checked twice", "WHEN a campaign page is created THEN the brand agent checks it and finds it OK AND then it is published AND after that the brand agent checks it again")),
         "follow": ("Foreign pages", "A foreign page SHALL be translated, tagged, published and cached in this order.",
                    ("A foreign page goes through every agent", "WHEN a foreign page is created THEN the translation agent translates it AND then the seo agent tags it AND then it is published AND after that the cache agent refreshes the cache"))},
        {"after": ("add-flash-sale-pages", "A flash sale can't wait for the brand agent."),
         "before": ("add-search-first-pages", "Search-first pages are tagged in the source language."),
         "last": ("add-outage-pages", "During an outage nothing may run after the notice."),
         "same": ("add-sale-pages", "Sales are announced on pages of their own."),
         "again": ("add-campaign-pages", "Campaign pages are checked again once they're live."),
         "follow": ("add-foreign-pages", "The shop opens in a second country.")}),
}


def main() -> None:
    for name, projects in (("eval43", PROJECTS43), ("order_dev", PROJECTS_ORDER_DEV)):
        root = SETS / name
        print(f"wrote {write_projects(root, projects)} projects to {root}/")


if __name__ == "__main__":
    main()
