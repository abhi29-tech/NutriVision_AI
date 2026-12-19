# Integration status

## Completed in Stage 1

- Shared organic-wellness theme, reusable UI components, session-state helpers, and navigation shell.
- Typed service contracts, provider selection, adapters, temporary providers, and a shared status report.
- Focused service tests and this integration guide.
- Pages show unavailable nutrition and recommendation states; the scanner has no hard-coded food list, and dashboard charts/totals are not fabricated.

No Member 1–3 implementation modules or verified-food fixtures are connected yet. Missing integrations are reported as unavailable; the UI and services do not fabricate predictions, nutrition, targets, or recommendations.

## Provider status

| Service | Current provider | Availability | Owner / expected integration | Stage 1 behaviour |
|---|---|---:|---|---|
| Authentication | SQLite | Available | Member 4 / `src/db/database.py` | Accounts persist; passwords are salted PBKDF2-SHA256 hashes. |
| Profile | SQLite | Available | Member 4 / `src/db/database.py` | Profiles persist as validated JSON. |
| Health metrics | Unavailable | Not connected | Member 3 / `src/health/metrics.py` | `compute_targets` raises `ProviderUnavailableError`; no targets are shown. The Member 3 file is untouched. |
| Nutrition lookup | Unavailable | Not connected | Member 3 / `src/nutrition/` and `data/nutrition/` | Food list is empty; lookups return `None`; missing verified values raise `DataUnavailableError`. No fixture rows were copied. |
| Food recognition | Manual mode | Not connected | Member 2 / `src/classification/predict.py` and `models/best_model.pt` | `is_model_available()` is `False`; `predict_food` raises `ProviderUnavailableError`. |
| Meal log | Temporary session provider | Available | Member 4 / `src/services/temp/log.py` | Accepts only entries marked as verified with a source reference and complete, finite nutrient values; does not create nutrition values. |
| Activity | Temporary session provider | Available | Member 4 / `src/services/temp/activity.py` | Stores manually entered step counts in session state only. |
| Recommendations and swaps | Unavailable | Not connected | Member 3 / `src/recommend/planner.py`, `src/recommend/swaps.py` | Planner and swap calls raise `ProviderUnavailableError` until verified data and the real provider are available. |
| Saved daily plan | Unavailable | Not connected | Member 4 / `src/services/plan_service.py` | Plan persistence, swaps, undo, and mark-as-eaten are explicit unavailable operations pending the plan-storage stage. |

## Public contracts

UI code should call only `src.services` adapters. The contract types and shared error types are in `src/services/contracts.py`.

| Adapter | Main functions |
|---|---|
| `auth_service` | `register_user`, `authenticate_user`, `get_user`, `change_password`, `reset_password` |
| `profile_service` | `get_profile`, `save_profile`, `update_goal` |
| `health_service` | `compute_targets(profile)` |
| `nutrition_service` | `list_foods`, `get_food`, `nutrition_for_portion` |
| `recognition_service` | `is_model_available`, `predict_food(image)` |
| `log_service` | `add_meal`, `swap_meal`, `list_meals`, `today_totals` |
| `activity_service` | `save_steps`, `get_steps`, `steps_series` |
| `recommendation_service` | `plan_day`, `suggest_swaps` |
| `plan_service` | `get_or_create_plan`, `regenerate_plan`, `swap_plan_item`, `undo_swap`, `mark_item_eaten`, `plan_totals` |

The v2/v3 names, meal-slot identifiers, and data shapes are documented in the prompts and typed in `contracts.py`. When a real module differs, adapt its output inside its service adapter; do not change another member's module.

## Next stage: v3 Stage 2 (authentication and profile persistence)

Completed:

1. SQLite schema initialization for `schema_version`, `users`, and `profiles`.
2. SQLite auth/profile providers registered alongside the temporary providers.
3. Login, signup, profile saving and profile-aware routing updated through service adapters.
4. Password reset is available only through `scripts/reset_password.py`; no email reset service is claimed.
5. Account and profile data persist across application restarts.

## Later integration stages

- v3 Stage 3: connect Member 3 health metrics through `health_service`, preserving the existing contract and safety gate.
- v3 Stage 4: connect the Dashboard to verified targets and persisted meal/activity data.
- v3 Stage 5: connect Member 3 planning and swaps through `recommendation_service` and implement saved-plan persistence in `plan_service`.
- v3 Stage 6: connect approved nutrition data and Member 3's lookup through `nutrition_service`; do not invent missing rows.
- v3 Stage 6: connect Member 1 class names/transforms and Member 2's classifier through `recognition_service`; keep model weights out of Git.
- Later: persist meal logs and activity, then complete their UI workflows.

## Future requirement: diet-preference imagery (recorded 18 Dec 2026, not implemented)

Food imagery in the Diet Planner and inline Smart Swaps must match the user's dietary
preference (`Profile.diet_type`: `veg` Vegetarian, `non_veg` Non-Vegetarian, `both` Both Veg &
Non-Veg) and the meals actually recommended for them.

- Photos follow the food, never the other way round. A meal card or swap alternative shows a
  food photo only for the food that Member 3's `recommendation_service` returned, keyed by its
  verified food identifier (`app/assets/foods/<food_id>.jpg`). Changing a photo without
  changing the underlying recommendation is not allowed.
- Diet filtering happens in Member 3's recommendation and nutrition services, not in the UI.
  The UI must not hide, relabel or re-photograph foods to make a plan look veg or non-veg.
- Each food photo needs a register row in `app/assets/ASSETS.md` stating the dish and whether
  it is vegetarian, contains egg, or contains meat/fish, so a mismatch can be checked.
- If no verified photo exists for a recommended food, show the branded fallback tile.
- Applies to: Diet Planner meal cards, Smart Swaps alternatives (inline and the secondary page),
  and any later food imagery on the Dashboard.

## Diet Planner integration points (Batch 4, recorded 18 Dec 2026)

The Diet Planner (`app/views/diet_planner.py`) and its inline Smart Swaps are built on the existing contracts. Today every call below returns "unavailable", so the page shows honest empty states. No sample meals exist in the app; populated states are tested only with stand-in providers inside `tests/test_diet_planner.py`.

| UI need | Call | Expected from the provider |
| --- | --- | --- |
| Today's plan | `plan_service.get_or_create_plan(user_id, day)` | `Plan` with `slots[slot] = {"target_kcal", "items": [PlanItem]}` for `breakfast`, `mid_morning`, `lunch`, `evening`, `dinner` |
| Day totals | `plan_service.plan_totals(plan)` | Sums of verified items only |
| Safety gate | `health_service.compute_targets(profile)` | `allowed: False` + `safety_message` hides the plan and swaps |
| Swap alternatives | `recommendation_service.suggest_swaps(food_name, grams, profile, remaining_kcal)` | `{"alternatives": [SwapAlternative], "message"}`; `remaining_kcal` is `None` until targets exist |
| Save a swap | `plan_service.swap_plan_item(user_id, day, item_id, alternative)` | Updated `Plan`; the item keeps `swapped_from` |

- **Diet filtering belongs to the services.** The UI passes the saved profile unchanged and shows exactly the foods returned. It does not filter by `diet_type`.
- **Nutrition is shown only when verified:** every key in `kcal`, `protein_g`, `carb_g`, `fat_g`, `fibre_g` is a non-negative number and `data_source` is set. Otherwise the card says the details aren't verified.
- **Photos:** `app/assets/foods/<food_id>.jpg`, matched on the exact `food_id`. There is no fallback to another food's photo; a missing file shows a placeholder. Member 3's `food_id` values must be lower-case letters, digits and underscores.
- **Diet preference codes (approved 18 Dec 2026):** `veg` Vegetarian, `non_veg` Non-Vegetarian, `both` Both Veg & Non-Veg (`contracts.DIET_CODES`). Member 3's `plan_day` and `suggest_swaps` must accept all three; `both` means vegetarian and non-vegetarian foods are both allowed.
- **Retired `egg` code:** profiles saved with `egg` are kept unchanged in the database and never converted automatically (`contracts.LEGACY_DIET_CODES`). It can no longer be saved. Until the user picks a new option on Health Profile and saves, the Diet Planner and Smart Swaps show an update card and never call the plan or swap services, Nutrition Analysis shows "Needs updating", and goal saves ask the user to update first.

Every integration requires a file comparison and approval before importing/copying member deliverables. Update this document and run focused tests when each provider changes.
