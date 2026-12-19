# NutriVision AI image assets

All images used by the application are stored locally in this folder. Nothing is
hotlinked at runtime. Every file must have a row in the table below with its exact
source URL, author and licence before it is referenced in code.

## Folder structure

| Folder | Purpose | Target size | Aspect ratio | Max file size |
|---|---|---:|---:|---:|
| `brand/` | Large editorial photography for authentication, welcome and page headers | 1600 px on the long edge | 4:5 (auth) or 16:9 (headers) | 300 KB |
| `foods/` | Meal-slot and food photography for cards | 800 x 600 | 4:3 | 200 KB |

Rules:

- Use only real food photography. No AI-generated, illustrated or cartoon images.
- Meal-slot photos are decorative section imagery. They must never be presented as a
  user's planned, recognised or logged food. A food-specific photo may only be shown
  when a verified food with that identifier exists (`foods/<food_id>.jpg`).
- When a file is missing, components fall back to the branded gradient tile.
- Images are resized at download time (Unsplash `w`, `h`, `fit=crop`, `q` and `fm=jpg`
  parameters); no image-processing dependency is added. `signin_bowl.jpg` (like the
  earlier `signin_khichdi.jpg` and `login_hero.jpg`) is a 4:5 portrait crop so it fills the split-screen photo panel;
  `signup_palak_paneer.jpg` is a 3:2 landscape crop for the Create account panel.
- Food photos must follow the user's dietary preference (`diet_type`: `veg`, `non_veg`,
  `both`) once Member 3's recommendations are connected. A photo may only change
  together with the recommended food it shows; see "Future requirement: diet-preference
  imagery" in `docs/INTEGRATION_STATUS.md`.

## Image register

Status: **approved and downloaded on 18 Dec 2026.** Each file was inspected at full
resolution for subject accuracy, watermarks and signs of AI generation before download.

All photos below are published on Unsplash under the
[Unsplash License](https://unsplash.com/license): free to use for commercial and
non-commercial purposes, attribution not required (credited here anyway). The
licence does not permit selling unaltered copies or compiling photos to replicate
Unsplash.

| File | Used on | Subject | Photographer | Source | Licence | Size |
|---|---|---|---|---|---|---|
| `brand/signin_bowl.jpg` | Sign in, password recovery | Nutrition bowl: quinoa, roasted chickpeas, kale, snap peas, nectarine, avocado, red onion and pistachios | Sonny Mauricio | https://unsplash.com/photos/a-blue-bowl-filled-with-vegetables-and-a-wooden-spoon-yhc4pSbl01A | Unsplash License | 1080x1350 (centre crop of 4160x5200), 177 KB |
| `brand/signin_khichdi.jpg` | Not used since 18 Dec 2026 (Sign in now uses `signin_bowl.jpg`); kept, not deleted | Khichdi in a white bowl, with chana dal and whole grains beside it (Bengaluru) | Mario Raj | https://unsplash.com/photos/yellow-rice-on-white-ceramic-plate-shQwbFhz5tI | Unsplash License | 1080x1350 (centre crop of 4096x5760), 232 KB |
| `brand/signup_palak_paneer.jpg` | Create account | Palak paneer: paneer cubes in spinach curry | Kanwardeep Kaur | https://unsplash.com/photos/sliced-cucumber-in-white-ceramic-bowl-jTv_cWxEtFs | Unsplash License | 1600x1067 (from 5101x3396), 258 KB |
| `brand/login_hero.jpg` | Not used since 18 Dec 2026 (Sign in later used `signin_khichdi.jpg`, now `signin_bowl.jpg`); kept, not deleted | South Indian meal on banana leaf | Saktheeswaran Govindarajan | https://unsplash.com/photos/traditional-south-indian-meal-on-leaf-yCIcDyKm440 | Unsplash License | 1080x1350, 286 KB |
| `brand/welcome_spread.jpg` | Dashboard welcome band (Create account until 18 Dec 2026) | Idli and sambar on banana leaf | Prateek Jaiswal | https://unsplash.com/photos/a-green-tray-topped-with-different-types-of-food-lY2m5lxJrmQ | Unsplash License | 1600x1068, 243 KB |
| `foods/idli_chutney.jpg` | Breakfast | Idli with coconut chutney | Shreyak Singh | https://unsplash.com/photos/sliced-bread-on-green-table-gFB1IPmH6RE | Unsplash License | 800x600, 75 KB |
| `foods/dosa.jpg` | Breakfast, Food scanner | Plain dosa with sambar and chutneys | Zoshua Colah | https://unsplash.com/photos/a-crispy-dosa-with-dips-on-a-silver-tray-zKmzgVixk_I | Unsplash License | 800x600, 104 KB |
| `foods/poha.jpg` | Breakfast | Poha with peanuts and lime | Zoshua Colah | https://unsplash.com/photos/poha-breakfast-with-peanuts-and-lime-_yxndM0wO8c | Unsplash License | 800x600, 133 KB |
| `foods/mango.jpg` | Mid-morning | Sliced mango on banana leaf | Fedor | https://unsplash.com/photos/sliced-fruit-on-white-ceramic-bowl-BRiT_s3tN6Y | Unsplash License | 800x600, 114 KB |
| `foods/mixed_nuts.jpg` | Mid-morning, Evening | Almonds, cashews, pistachios and walnuts | Naveena V | https://unsplash.com/photos/four-bowls-of-assorted-nuts-on-a-dark-surface-rapNRod3W1s | Unsplash License | 800x600, 63 KB |
| `foods/sprouts_salad.jpg` | Evening | Moong sprouts salad | Sumeet B | https://unsplash.com/photos/black-ceramic-bowl-with-vegetable-salad-RBZOEB_Ea4s | Unsplash License | 800x600, 167 KB |
| `foods/home_thali.jpg` | Lunch | Rice, dal, chapati and sabzi thali | Zoshua Colah | https://unsplash.com/photos/thali-meal-with-rice-and-curry-lwhJRQ1d_Do | Unsplash License | 800x600, 121 KB |
| `foods/north_indian_thali.jpg` | Lunch, Diet planner header | Vegetarian thali: multigrain roti, aloo sabzi, mixed-vegetable sabzi, thekua, cashews and buttermilk (photographed in Mumbai) | fuseviews | https://unsplash.com/photos/a-metal-tray-topped-with-different-types-of-food-bKmSUcAGrvI | Unsplash License | 800x600, 102 KB |
| `foods/chapati.jpg` | Dinner | Chapati stack | Usman Yousaf | https://unsplash.com/photos/brown-bread-on-red-and-white-textile-4GDW-Rt4BVQ | Unsplash License | 800x600, 99 KB |
| `foods/aloo_matar.jpg` | Dinner | Aloo matar curry | Rimsha Noor | https://unsplash.com/photos/a-bowl-of-stew-with-a-spoon-and-spoons-next-to-it-ON36i-YCFTM | Unsplash License | 800x600, 106 KB |

### Rejected during review

| Candidate | Reason |
|---|---|
| Fruit bowl in coconut shell (Jo Sonn) | Heavily styled; berries and cherries, not everyday Indian fruit |
| Salad with corn and cheese (Md Shohan Ridoy) | Western salad, not Indian |
| Paratha with meat curry (Ananthan Chithiraikani) | Not chapati; non-vegetarian dish for a vegetarian dinner slot |
| North Indian thali on pink cloth (Barun Ghosh) | Bright pink background distracts from the food |
| Thali with rice and sides, overhead (Abhishek Sanwa Limbu; shortlisted and re-checked as candidate E) | Photographer documents it as a Nepali thali from Kathmandu, so it cannot be labelled Indian |
| Papaya slices (Valladares) | Visible photographer watermark |
| Chana with roti (stock) | Promotional number sticker in the frame |
| Chana masala ringed with star anise | Excessively staged |
