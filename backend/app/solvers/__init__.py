"""Problem-type library for NCTB class 9-10 General Math, and the recognizer that picks the type.

Recognition order:
  1. rule-based recognizers, most specific first (offline, instant)
  2. if none match and an AI provider is set: the model picks a type id and extracts its parameters as JSON.
     It never computes anything; the solver does.
"""
import json
import logging
import re

from .. import llm
from . import algebra, chemistry, expression, geometry, graphs, more, physics, stats, extension  # noqa: F401  (registers solvers)
from . import physics_more, chem_more, word_more  # noqa: F401  (added types: must load after physics and chemistry)
from . import chem_shape  # noqa: F401  (hybridization, shape and bond angle)
from . import chem_gap3  # noqa: F401  (batch 3 chem)
from . import reaction_engine  # noqa: F401  (reaction prediction, formula writer, trends, galvanic)
from . import chem_gap2  # noqa: F401  (batch 2 chem)
from . import math_batch2  # noqa: F401  (batch 2 math)
from . import hsc_solvers  # noqa: F401  (HSC Physics, Chemistry, Higher Math 1st & 2nd paper)
from . import hsc_math2  # noqa: F401  (HSC LP, Conics, Circles, Binomial, Inverse Trig, Resultants, Calculus)
from .expression import is_pure_math, tolerant
from .chemistry import CHAPTERS_CHEM
from .physics import CHAPTERS_PHY
from .base import REGISTRY, Result, clean, math_spans

log = logging.getLogger("bondhu.solvers")

SCIENCE_ORDER = ["chem_stoichiometry", "chem_bond_energy", "chem_balance", "chem_empirical", "chem_molarity", "chem_ph", "chem_percent", "chem_isotope",
                 "chem_oxidation", "chem_atom_structure", "chem_graham", "chem_mole", "chem_molar_mass",
                 "phy_vernier", "phy_error", "phy_transformer", "phy_electric_bill", "phy_resistivity", "phy_capacitor", "phy_coulomb", "phy_coulomb_force", "phy_charge_current",
                 "phy_ohm", "phy_lens_power", "phy_refraction", "phy_mirror", "phy_lens", "phy_echo", "phy_wave", "phy_expansion", "phy_heat",
                 "phy_buoyancy", "phy_pressure", "phy_power", "phy_energy", "phy_work", "phy_collision", "phy_momentum", "phy_force", "phy_weight",
                 "phy_free_fall", "phy_motion", "phy_speed", "phy_density"]
CHEM_GAP2 = ["chem_salt_from_acid_base", "chem_combustion_mass", "chem_reaction_classify",
             "chem_oxide_character", "chem_bond_type", "chem_hydrocarbon", "chem_mass_chain"]
NEW_FIRST = ["chem_reaction_predict", "chem_formula_writer", "chem_trend", "chem_galvanic",
             "phy_snell", "phy_floating", "phy_ice_mixing", "phy_latent_heat", "phy_temp_scale",
             "phy_cells", "phy_plane_mirror", "phy_gravitation", "phy_spring_energy", "phy_charge_equilibrium",
             "phy_error_propagation", "phy_sound_temp", "phy_youngs_modulus", "phy_crown_density", "phy_density_heating",
             "phy_transformer_dc", "phy_decay_daughter", "chem_nuclear_decay", "hsc_phy_vector", "hsc_phy_projectile", "hsc_phy_shm", "hsc_phy_thermo", "hsc_phy_relativity",
             "hsc_chem_kp_kc", "hsc_chem_gas", "hsc_chem_decomp",
             "hsc_math_lp", "hsc_math_conics", "hsc_math_circle", "hsc_math_inv_trig", "hsc_math_resultant",
             "hsc_math_binomial_term",
             "hsc_math_matrix", "hsc_math_line", "hsc_math_complex", "hsc_math_perm_comb", "hsc_math_inequality",
             "chem_hybrid", "phy_logic_gate", "phy_number_system", "phy_dimension", "phy_vt_graph", "phy_half_life", "phy_hydraulic", "phy_mixing",
             "phy_expansion_av", "phy_network_mixed", "phy_network", "chem_electrolysis", "hsc_chem_faraday", "chem_redox", "chem_dot_cross",
             "word_train", "word_meeting", "word_boat", "word_work", "word_interest", "word_profit", "word_mixture",
             "ages_ratio_future", "perimeter_ratio_sides", "ages_father_son", "ap_sum_given", "gp_first_second",
             "parallelogram_diagonal", "regular_polygon_area", "circle_theorem_angle", "figure_angle", "trapezium_area", "shaded_area"]
MATH_BATCH1 = ["construction_steps", "similar_recurring", "trig_conjugate", "balloon_two_post",
               "area_relation", "proof_guide", "series_last", "prime_count", "number_between",
               "subsets", "symmetry_named", "classify_number", "weighted_mean"]
MATH_BATCH2 = ["log_char_mantissa", "construction_triangle", "proof_guide_applied",
               "clock_angle", "word_quadratic", "word_digit_fraction", "mensuration_inverse"]
PHY_BATCH2 = ["phy_unit_conversion", "phy_tir_critical", "phy_electric_field", "phy_pendulum",
              "phy_mass_energy", "phy_mixture_density", "phy_efficiency_stages", "phy_force_time"]
CHEM_GAP3 = ["chem_hydrolysis", "chem_le_chatelier", "chem_rate_factors", "chem_hazard_symbol",
             "chem_separation", "chem_heating_curve", "chem_isotope_reverse", "chem_group_family",
             "chem_ppm_percent", "chem_exo_endo", "chem_strong_weak",
             "chem_ph_dilution", "chem_extraction_method", "chem_polymer"]
PHY_BATCH3 = ["phy_motion_stages", "phy_dt_graph", "phy_group_current", "phy_work_friction", "phy_momentum_rebound", "phy_displacement",
              "phy_reflection_angle", "phy_throw_height", "phy_motor_efficiency",
              "phy_pendulum_ratio", "phy_wave_media"]
MATH_BATCH3 = ["border_path", "cone_inverse", "three_digit_number", "consecutive_proof",
               "surd_nature", "set_finite_infinite", "ordered_pair", "remainder_divisors",
               "function_identity", "cost_sharing", "condition_mcq", "degree_roots",
               "bench_queue", "trig_complementary", "ab_sumdiff", "two_point_height",
               "shadow_angle", "ratio_transform", "percent_scaling", "literal_system",
               "salary_increment", "series_general_term", "ap_inverse_n", "gp_term_ratio",
               "parallel_cut_bisector", "wheel_revolutions", "solids_applied",
               "triangle_feasibility"]
ORDER = CHEM_GAP3 + PHY_BATCH3 + MATH_BATCH3 + MATH_BATCH2 + MATH_BATCH1 + CHEM_GAP2 + ["chem_change_type"] + PHY_BATCH2 + NEW_FIRST + ["phy_network","poly_derivative","poly_integral","hsc_math_calculus","stats_chart", "graph_equation"] + SCIENCE_ORDER + ["word_ages", "word_digits", "prove_irrational", "prove_identity", "set_builder", "relation_domain_range", "cartesian_product", "sets",
         "venn_count", "recurring_arithmetic", "recurring_decimal", "sqrt_approx", "probability", "stats_word", "statistics", "series_more", "series",
         "proportional", "ratio_numbers", "profit_loss_ratio", "ratio", "log_from_given", "scientific_form",
         "log_expression", "logarithm", "remainder_theorem", "cube_identity", "difference_of_squares", "expand", "broken_tree", "angle_depression", "height_distance", "trig_ratios_from_one", "trig_equation",
         "trig_value", "symmetry", "similar_triangles", "circle_numbers", "triangle_inequality", "angle_pair",
         "triangle_angles", "pythagoras", "polygon_angles", "mensuration_more", "mensuration", "factorise", "simplify", "algebraic_simplify", "function_value",
         "system_consistency", "conditional_value", "simultaneous", "equation_one_var", "equation_letter", "arithmetic", "expression"]


def recognize_all(text: str):
    """Every type whose recognizer accepts the text, in ORDER."""
    for type_id in ORDER:
        try:
            params = REGISTRY[type_id].recognize(text)
        except Exception as e:
            log.debug("recognizer %s failed: %s", type_id, e)
            params = None
        if params:
            yield type_id, params


def recognize(text: str) -> tuple[str, dict] | None:
    for type_id in ORDER:
        try:
            params = REGISTRY[type_id].recognize(text)
        except Exception as e:  # a recognizer bug must never break Ask
            log.debug("recognizer %s failed: %s", type_id, e)
            params = None
        if params:
            return type_id, params
    return None


def _ai_extract(text: str) -> tuple[str, dict] | None:
    if not llm.enabled():
        return None
    catalogue = "\n".join(f"- {s.id}: {s.name_en}. params: {json.dumps(s.params)}" for s in REGISTRY.values())
    prompt = ("Classify this Bangladeshi SSC General Math problem into exactly one type and extract its parameters.\n"
              "Do NOT solve it. Copy numbers exactly. Reply with JSON only: {\"type\": \"<id>\", \"params\": {...}} "
              "or {\"type\": null} if none fits.\n\nTYPES:\n" + catalogue + "\n\nPROBLEM:\n" + text)
    out = llm.complete_json(prompt)
    if not out or not out.get("type") or out["type"] not in REGISTRY:
        return None
    return out["type"], out.get("params") or {}


LENIENT = {"expression", "equation_letter"}  # catch-alls for bare math; strict callers (photo reading) skip them


def _solve_rules(text: str, strict: bool = False) -> Result | None:
    for type_id, params in recognize_all(text):
        if strict and type_id in LENIENT:
            continue
        try:
            return REGISTRY[type_id].solve(params)
        except Exception as e:
            log.info("rule solve failed for %s: %s", type_id, e)
    return None


def solve(text: str, strict: bool = False) -> Result | None:
    """strict: only the book's problem types on the text as written (photo reading uses this to judge a reading)."""
    from ..textutil import normalize_pdf_math
    text = normalize_pdf_math(text)
    # Try every type that recognizes the text; the first one that solves cleanly wins.
    res = _solve_rules(text, strict=True) if strict else _lenient(text)
    if res:
        return res
    ai = _ai_extract(text)
    if ai:
        try:
            return REGISTRY[ai[0]].solve(ai[1])
        except Exception as e:
            log.info("AI-extracted solve failed for %s: %s", ai[0], e)
    return None


def solve_rules(text: str) -> Result | None:
    """The checked rule solvers only, never the AI extractor: used when a student changes a given value."""
    return _lenient(text)


def _lenient(text: str) -> Result | None:
    # The loose ways students type math (x*x, x গুণ x, x2, x**2, x স্কয়ার, a+b whole square) get a second reading.
    # When that reading is pure math ('x square + 2x + 1'), it goes first, so a word like 'square' can't pull
    # the question to the wrong solver.
    loose = tolerant(text)
    differs = loose != clean(text)
    if differs and is_pure_math(loose):
        res = _solve_rules(loose)
        if res:
            return res
    res = _solve_rules(text)
    if res:
        return res
    if differs:
        return _solve_rules(loose)
    return None


def guesses(text: str, limit: int = 3) -> list[str]:
    """When nothing understood the message: rewritten versions of the math in it that do solve, best first.
    The app shows them as buttons ('did you mean ...?'), so a near miss is one tap away instead of a dead end."""
    loose = tolerant(text)
    found: list[str] = []

    def add(cand: str) -> None:
        cand = re.sub(r"^\s*[a-z]{2,3}\s+|\s+[a-z]{2,3}\s*$", "", cand).strip(" ,.")  # 'x*x + y*y ta' -> 'x*x + y*y'
        if cand and cand not in found and len(found) < limit:
            try:
                if solve(cand) is not None:
                    found.append(cand)
            except Exception:
                pass

    spans = sorted(math_spans(loose), key=len, reverse=True)
    eqs = [s_ for s_ in spans if "=" in s_ and not s_.endswith("=") and not s_.startswith("=")]
    if len(eqs) >= 2:
        add(", ".join(eqs[:2]))
    for s_ in spans[:3]:
        if "=" in s_:
            add(s_)
        elif re.search(r"[a-z]", s_):
            add(s_)
            if re.search(r"\^|([a-z])\s*\*?\s*\1|[a-z]\s*\*?\s*[a-z]", s_):  # degree 2 or more: factorising may help
                add(f"factorise {s_}")
        else:
            add(s_)
    nums = re.findall(r"-?\d+(?:\.\d+)?", clean(text))
    non_stats = re.search(r"[<≤>≥∈{}|°=]|কোণ|বল|বেগ|লব্ধি|রোধ|তড়িৎ|sin|cos|tan|lim|integrate|diff|km/h|m/s|atm|mol", text, re.I)
    if len(nums) >= 3 and not non_stats and not re.search(r"[a-z]\s*[=+\-*/^]|[=+*/^]\s*[a-z]", loose.lower()):
        add("mean, median and mode of " + ", ".join(nums))
    return found


# Chapter names of NCTB General Math, class 9-10. Check against the printed edition the team uses.
CHAPTERS = {1: "বাস্তব সংখ্যা", 2: "সেট ও ফাংশন", 3: "বীজগাণিতিক রাশি", 4: "সূচক ও লগারিদম", 5: "এক চলকবিশিষ্ট সমীকরণ",
            6: "রেখা, কোণ ও ত্রিভুজ", 7: "ব্যবহারিক জ্যামিতি", 8: "বৃত্ত", 9: "ত্রিকোণমিতিক অনুপাত", 10: "দূরত্ব ও উচ্চতা",
            11: "বীজগাণিতিক অনুপাত ও সমানুপাত", 12: "দুই চলকবিশিষ্ট সরল সহসমীকরণ", 13: "সসীম ধারা",
            14: "অনুপাত, সদৃশতা ও প্রতিসমতা", 15: "ক্ষেত্রফল সম্পর্কিত উপপাদ্য ও সম্পাদ্য", 16: "পরিমিতি", 17: "পরিসংখ্যান"}
BOOK = "NCTB সাধারণ গণিত (৯ম-১০ম)"


BOOKS = {"math": BOOK, "physics": "NCTB পদার্থবিজ্ঞান (৯ম-১০ম)", "chemistry": "NCTB রসায়ন (৯ম-১০ম)"}


def chapter_name(subject: str, chapter: int, lang: str = "bn") -> str | None:
    if subject == "physics":
        n = CHAPTERS_PHY.get(chapter)
    elif subject == "chemistry":
        n = CHAPTERS_CHEM.get(chapter)
    else:
        return CHAPTERS.get(chapter)
    return n and (n[0] if lang == "bn" else n[1])


def catalogue(subject: str | None = None) -> list[dict]:
    return [{"id": s.id, "subject": s.subject, "chapter": s.chapter, "chapter_name": chapter_name(s.subject, s.chapter), "name_bn": s.name_bn,
             "name_en": s.name_en, "examples": s.examples}
            for s in sorted(REGISTRY.values(), key=lambda s: (s.subject, s.chapter, s.id)) if subject in (None, s.subject)]
