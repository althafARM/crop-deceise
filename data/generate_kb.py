"""
Generates the domain-specific knowledge base (data/knowledge_base/*.md) used
by the RAG pipeline. Each file = one document covering a chilli (Capsicum
annuum) disease/disorder: pathogen, symptoms, favourable conditions,
chemical treatment, organic/cultural treatment, and prevention.

Run once: python data/generate_kb.py
"""
import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "knowledge_base")
os.makedirs(OUT_DIR, exist_ok=True)

DOCS = {

"anthracnose": """# Anthracnose (Fruit Rot)
Pathogen: Colletotrichum capsici / C. gloeosporioides (fungus)

Symptoms: Sunken, circular, water-soaked spots on ripening fruit that enlarge
into dark brown-to-black lesions with concentric rings of tiny black dots
(fungal fruiting bodies). Leaves may show small brown spots. Fruit often
rots and drops prematurely.

Favourable conditions: Warm humid weather (25-30°C), prolonged leaf wetness,
overhead irrigation, poor field sanitation, dense planting.

Chemical treatment: Spray Mancozeb (0.25%) or Carbendazim (0.1%) or
Azoxystrobin at 7-10 day intervals starting at flowering; alternate
fungicide groups to avoid resistance.

Organic/cultural treatment: Remove and destroy infected fruit/debris,
improve air circulation, avoid overhead watering, apply neem oil or
Trichoderma-based bio-fungicide, use copper-based sprays.

Prevention: Use certified disease-free seed, crop rotation with
non-solanaceous crops (2-3 years), staking to keep fruit off soil,
resistant/tolerant varieties where available.
""",

"bacterial_wilt": """# Bacterial Wilt
Pathogen: Ralstonia solanacearum (bacterium)

Symptoms: Sudden wilting of the whole plant while leaves stay green
initially, especially during the hottest part of the day, later recovering
at night before permanent collapse. Cutting the stem near soil level and
placing it in water shows a milky bacterial ooze streaming out. No leaf
spotting is typical - the defining sign is rapid, green wilt.

Favourable conditions: Warm soil (30-35°C), high soil moisture, poorly
drained/waterlogged fields, previous solanaceous crop history (tomato,
brinjal, potato) in the same field.

Chemical treatment: No effective curative chemical once infected; soil
solarization and bleaching powder/copper oxychloride soil drenching around
healthy plants can slow spread.

Organic/cultural treatment: Remove and burn wilted plants immediately
(do not compost), improve drainage, apply Pseudomonas fluorescens or
Trichoderma as soil bio-control, avoid working in wet fields (spreads
bacteria on tools/hands).

Prevention: Long crop rotation (3-4 years) with non-host crops, raised
beds, use of resistant rootstock/grafted seedlings, avoid planting in
low-lying waterlogged plots.
""",

"chilli_leaf_curl_virus": """# Chilli Leaf Curl Virus (ChiLCV)
Pathogen: Begomovirus, transmitted by whitefly (Bemisia tabaci)

Symptoms: Upward or downward curling and puckering of leaves, leaf
thickening, vein swelling/darkening, stunted bushy growth, reduced flower
and fruit set. Severely affected plants become bushy and unproductive.

Favourable conditions: Hot dry weather that favours whitefly population
build-up, continuous chilli/solanaceous cropping, presence of weed hosts
around the field.

Chemical treatment: No direct cure for the virus; control the whitefly
vector with Imidacloprid or Thiamethoxam seed treatment, or foliar sprays
of Acetamiprid, rotating insecticide groups to prevent resistance.

Organic/cultural treatment: Yellow sticky traps for whitefly monitoring
and mass trapping, neem oil (1500 ppm) sprays every 7 days, reflective
silver mulch to repel whitefly, remove and destroy infected plants early.

Prevention: Use virus-tolerant/resistant varieties, raise nursery under
insect-proof net, remove weed hosts, avoid planting near older infected
chilli/tomato fields.
""",

"powdery_mildew": """# Powdery Mildew
Pathogen: Leveillula taurica (fungus)

Symptoms: Pale yellow patches on the upper leaf surface with a
corresponding white-to-grey powdery fungal growth on the lower surface.
Older leaves yellow and drop prematurely, reducing yield and fruit
sunscald exposure.

Favourable conditions: Warm days, cool nights, high humidity but dry leaf
surfaces, dense canopy with poor air movement.

Chemical treatment: Sulphur-based fungicides (wettable sulphur 0.2%),
Hexaconazole, or Myclobutanil sprayed at first sign, repeated every
10-14 days.

Organic/cultural treatment: Milk spray (1:9 milk-to-water) or potassium
bicarbonate spray, neem oil, improve plant spacing for airflow, remove
heavily infected lower leaves.

Prevention: Avoid excess nitrogen (promotes soft susceptible growth),
choose tolerant varieties, maintain adequate plant spacing.
""",

"cercospora_leaf_spot": """# Cercospora Leaf Spot (Frog-eye Leaf Spot)
Pathogen: Cercospora capsici (fungus)

Symptoms: Circular spots on leaves with a light tan/grey centre and dark
brown margin, giving a "frog-eye" appearance. Severe infection causes
heavy defoliation starting from lower leaves, weakening the plant and
exposing fruit to sunscald.

Favourable conditions: Warm humid weather, extended leaf wetness,
overhead irrigation, dense planting with poor ventilation.

Chemical treatment: Mancozeb (0.25%) or Chlorothalonil sprays at
10-day intervals; Copper oxychloride is also effective.

Organic/cultural treatment: Remove fallen infected leaves, avoid
overhead irrigation, apply neem-based sprays, ensure good field
sanitation between seasons.

Prevention: Crop rotation, balanced fertilization (avoid excess nitrogen),
resistant varieties, wider plant spacing.
""",

"damping_off": """# Damping Off (Nursery Stage)
Pathogen: Pythium spp. / Rhizoctonia solani (soil fungi)

Symptoms: Pre-emergence rotting of seed before sprouting, or post-emergence
collapse of young seedlings - a water-soaked lesion forms at the soil line,
the stem thins and the seedling topples over and dies. Occurs in patches
in the nursery bed.

Favourable conditions: Overwatered, poorly drained nursery soil, high
seedling density, cool wet conditions, contaminated or non-sterilized
potting mix.

Chemical treatment: Drench nursery beds with Captan or Metalaxyl + Mancozeb
before sowing; Carbendazim seed treatment.

Organic/cultural treatment: Solarize nursery soil before sowing, drench
with Trichoderma viride, use well-drained raised nursery beds, avoid
overcrowding and overwatering.

Prevention: Use sterilized potting media, treat seed before sowing,
maintain good nursery drainage and ventilation, do not reuse old
seedling trays without sterilization.
""",

"fusarium_wilt": """# Fusarium Wilt
Pathogen: Fusarium oxysporum f. sp. capsici (soil-borne fungus)

Symptoms: Yellowing and wilting typically starting on one side of the
plant or one branch, progressing upward; vascular browning visible when
the stem is cut lengthwise. Unlike bacterial wilt, progression is gradual
over days to weeks rather than sudden collapse.

Favourable conditions: Warm soil, acidic soil pH, continuous chilli
cultivation in the same field, stressed/water-deficit plants.

Chemical treatment: Soil drench with Carbendazim or Thiophanate-methyl
around the root zone at early symptom onset; seed treatment with
Trichoderma-based or chemical fungicide before sowing.

Organic/cultural treatment: Soil solarization, incorporate Trichoderma
harzianum into soil before planting, remove and destroy infected plants.

Prevention: Crop rotation (3+ years), resistant varieties, avoid water
stress, raise soil pH with lime if acidic, use disease-free transplants.
""",

"phytophthora_blight": """# Phytophthora Blight (Fruit and Root Rot)
Pathogen: Phytophthora capsici (oomycete/water mould)

Symptoms: Rapid wilting of the entire plant, dark water-soaked lesions at
the stem base near soil level, root rot, and fruit showing water-soaked
patches that develop white fungal growth in humid conditions. Can wipe
out large patches of a field within days after heavy rain.

Favourable conditions: Waterlogging, heavy rainfall, poorly drained
clay soils, splashing irrigation water spreading spores.

Chemical treatment: Metalaxyl-M + Mancozeb or Fosetyl-Al as soil drench
or foliar spray at first sign; apply preventively before monsoon in
known problem fields.

Organic/cultural treatment: Improve drainage with raised beds, avoid
flood irrigation, apply Trichoderma to soil, remove infected plants and
surrounding soil promptly.

Prevention: Raised bed cultivation, avoid low-lying waterlogged fields,
crop rotation, resistant varieties, mulching to reduce soil splash.
""",

"root_knot_nematode": """# Root-Knot Nematode
Pathogen: Meloidogyne spp. (plant-parasitic nematode)

Symptoms: Stunted, yellowing plants that wilt easily under mild heat
stress even with adequate soil moisture. Roots show characteristic
swollen knots/galls when dug up and washed. Yield drops significantly
in infested patches.

Favourable conditions: Sandy soils, warm soil temperatures, continuous
solanaceous or susceptible-crop cultivation without rotation.

Chemical treatment: Soil application of Carbofuran granules or
Fluopyram-based nematicides at planting; use with caution per local
regulations.

Organic/cultural treatment: Incorporate neem cake into soil, apply
Paecilomyces lilacinus bio-nematicide, solarize soil before planting,
intercrop/rotate with marigold (Tagetes) which suppresses nematodes.

Prevention: Crop rotation with non-host crops (cereals, marigold),
use nematode-free nursery soil, avoid moving infested soil between plots.
""",

"chilli_mosaic_virus": """# Chilli Mosaic Virus (CMV)
Pathogen: Cucumber Mosaic Virus / Chilli Veinal Mottle Virus, transmitted
by aphids

Symptoms: Mottled light-and-dark green mosaic pattern on leaves, leaf
distortion/narrowing (shoestring appearance in severe CMV cases), stunted
growth, small malformed fruit.

Favourable conditions: High aphid populations, presence of infected weed
hosts nearby, warm weather favouring aphid reproduction.

Chemical treatment: No cure for the virus itself; control aphid vectors
with Imidacloprid or Thiamethoxam sprays/seed treatment.

Organic/cultural treatment: Yellow sticky traps, neem oil sprays against
aphids, remove infected plants and nearby weed hosts, reflective mulch.

Prevention: Use virus-free certified seed, control weeds around the
field, avoid planting near cucurbit crops (shared CMV host), resistant
varieties where available.
""",

"thrips_damage": """# Thrips Damage
Pest: Scirtothrips dorsalis and related thrips species (not a disease,
but symptoms are commonly confused with viral infection)

Symptoms: Silvery/bronze streaking on leaves, upward curling of leaf
edges, distorted growing tips, scarring on fruit surface. Thrips also
transmit Tospoviruses which cause additional ringspot symptoms.

Favourable conditions: Hot dry weather, drought-stressed plants,
continuous cropping without break.

Chemical treatment: Spinosad, Fipronil, or Imidacloprid sprays targeting
thrips; rotate chemical groups to prevent resistance build-up.

Organic/cultural treatment: Blue sticky traps (thrips are more attracted
to blue than yellow), neem oil sprays, encourage predatory mites and
Orius bugs as biological control.

Prevention: Remove weed hosts, avoid drought stress with adequate
irrigation, use reflective mulch, monitor with sticky traps early in
the season.
""",

"broad_mite_damage": """# Broad Mite Damage
Pest: Polyphagotarsonemus latus (broad mite)

Symptoms: Downward curling and bronzing/thickening of young leaves,
distorted growing points, russeting on fruit skin. Damage is often
mistaken for viral leaf curl but broad mites are microscopic and require
a hand lens or lab check to confirm - the key distinguishing clue is
brittle, thickened, glossy-bronze new growth rather than the softer
puckering typical of ChiLCV.

Favourable conditions: Warm humid weather, dense canopy, continuous
cropping providing constant host tissue.

Chemical treatment: Sulphur dust/spray, Abamectin, or Spiromesifen
targeted at the growing points where mites concentrate.

Organic/cultural treatment: Neem oil sprays directed at shoot tips,
remove and destroy severely distorted shoots, encourage predatory mites.

Prevention: Avoid moving infested planting material between fields,
maintain field sanitation, monitor new growth regularly.
""",

"bacterial_spot": """# Bacterial Leaf Spot
Pathogen: Xanthomonas campestris pv. vesicatoria (bacterium)

Symptoms: Small, water-soaked spots on leaves that turn dark brown with
a yellow halo; spots may merge causing leaf yellowing and drop. Fruit can
show raised, scabby dark lesions.

Favourable conditions: Warm wet weather, overhead irrigation or wind-
driven rain, contaminated seed, working in wet fields.

Chemical treatment: Copper-based bactericides (Copper oxychloride/copper
hydroxide) combined with Mancozeb, applied preventively and repeated
every 7-10 days in wet weather.

Organic/cultural treatment: Remove infected debris, avoid overhead
watering, avoid handling wet plants, apply copper soap sprays.

Prevention: Use certified pathogen-free seed, crop rotation, avoid
working fields when foliage is wet, resistant varieties.
""",

"southern_blight": """# Southern Blight (Collar Rot)
Pathogen: Sclerotium rolfsii (fungus)

Symptoms: Sudden wilting of the plant with a brown lesion girdling the
stem at soil level, white fan-like fungal mycelium visible at the base,
and small round mustard-seed-like brown sclerotia on the stem/soil
surface - this sclerotia is the clearest identifying feature.

Favourable conditions: Hot humid weather, acidic sandy soils, plant
debris left in the field, dense planting with soil contact.

Chemical treatment: Soil drench with Tebuconazole or Carbendazim around
the collar region at first sign; PCNB (where locally permitted) as a
preventive soil treatment.

Organic/cultural treatment: Deep ploughing to bury sclerotia, apply
Trichoderma to soil, remove and destroy infected plant debris, avoid
mulch touching the stem base.

Prevention: Crop rotation with non-host crops, avoid excess soil
moisture at the stem base, raised beds, clean field sanitation.
""",

"verticillium_wilt": """# Verticillium Wilt
Pathogen: Verticillium dahliae (soil-borne fungus)

Symptoms: Gradual yellowing and wilting of lower leaves first, often
one-sided, with leaf margins curling; vascular tissue shows a light
tan-brown discoloration when the stem is cut (lighter than the darker
staining typical of Fusarium wilt). Progression is slow, over weeks.

Favourable conditions: Cooler soil temperatures than Fusarium wilt
prefers, continuous cropping of susceptible hosts, plant stress.

Chemical treatment: No fully effective curative fungicide; soil
fumigation before planting is used in severe chronic cases.

Organic/cultural treatment: Solarize soil, incorporate Trichoderma,
remove and destroy infected plants and roots after harvest.

Prevention: Long crop rotation (4+ years) with non-host crops (cereals),
resistant varieties, avoid planting after other Verticillium-susceptible
crops like tomato or eggplant.
""",

"nitrogen_deficiency": """# Nitrogen Deficiency (Physiological Disorder)
Cause: Insufficient available nitrogen in soil (not a pathogen)

Symptoms: Uniform pale yellow-green colour starting on older/lower
leaves, thin spindly stems, reduced growth and flowering, smaller fruit.
Unlike disease-related yellowing, there are no spots, lesions, or
patterns - just an overall pale colour progressing upward as deficiency
worsens.

Favourable conditions: Sandy soils with high leaching, low organic
matter, heavy rainfall washing out nitrogen, under-fertilized fields.

Treatment: Apply nitrogen fertilizer (urea or ammonium sulphate) as a
split top-dressing; foliar spray of 1-2% urea solution for a faster
short-term response.

Organic treatment: Compost, well-rotted farmyard manure, vermicompost,
or green manure incorporation to build soil nitrogen over time.

Prevention: Balanced fertilization program based on soil testing,
split nitrogen applications to reduce leaching loss, organic matter
incorporation to improve nutrient retention.
""",

"calcium_deficiency_ber": """# Calcium Deficiency / Blossom End Rot
Cause: Localized calcium deficiency in developing fruit, often triggered
by irregular watering rather than lack of soil calcium itself

Symptoms: A water-soaked spot at the blossom end (bottom) of the fruit
that enlarges and turns leathery, dark brown to black. Rest of the fruit
develops normally. Foliage usually looks healthy - the disorder is
fruit-specific.

Favourable conditions: Inconsistent irrigation (alternating drought and
flooding), high soil salinity, rapid vegetative growth outcompeting
fruit for calcium, excess nitrogen or potassium fertilization.

Treatment: Foliar calcium chloride/calcium nitrate spray (0.5%) on
developing fruit clusters; maintain even soil moisture with mulching
and consistent irrigation scheduling.

Organic treatment: Apply gypsum or ground eggshell/bone meal to soil,
mulch to stabilize soil moisture, avoid over-fertilizing with nitrogen.

Prevention: Consistent irrigation (drip irrigation with scheduling is
ideal), soil test and correct calcium levels before planting, avoid
excess nitrogen which promotes rapid growth relative to calcium supply.
""",

"sunscald": """# Sunscald (Physiological Disorder)
Cause: Direct sun exposure on fruit after sudden loss of leaf canopy
cover (not a pathogen)

Symptoms: A pale, blistered, papery patch on the sun-facing side of the
fruit which may later become sunken and colonized by secondary fungi
(turning black/mouldy). Occurs after defoliation from disease, pruning,
hail, or wind.

Favourable conditions: Intense sunlight combined with recent leaf loss
from disease (e.g. Cercospora leaf spot) or excessive pruning, high
daytime temperatures.

Treatment: There is no cure once scalded; remove affected fruit to
prevent secondary fungal rot spreading to healthy fruit.

Prevention: Maintain healthy foliage cover by controlling leaf-spot
diseases promptly, avoid over-pruning, use partial shade netting in
regions with very intense sun, ensure balanced fertilization for good
canopy growth.
""",

"downy_mildew": """# Downy Mildew
Pathogen: Peronospora/Hyaloperonospora spp. (oomycete)

Symptoms: Pale yellow patches on the upper leaf surface with a matching
greyish-purple fuzzy fungal growth on the lower surface (in cool, damp
conditions this fuzz is most visible in early morning). Leaves may curl
and drop in severe infections.

Favourable conditions: Cool, moist, humid nights and mornings, poor air
circulation, overhead irrigation late in the day.

Chemical treatment: Metalaxyl-M + Mancozeb or Cymoxanil-based fungicides
at first sign, repeated at 7-10 day intervals.

Organic/cultural treatment: Improve airflow through proper spacing,
avoid evening irrigation, apply copper-based sprays, remove infected
leaves promptly.

Prevention: Avoid dense planting, water early in the day so foliage
dries before night, resistant varieties where available.
""",

"white_mold": """# White Mold (Sclerotinia Stem Rot)
Pathogen: Sclerotinia sclerotiorum (fungus)

Symptoms: Water-soaked lesions on stems near the soil line or at branch
junctions, followed by dense white cottony fungal growth, and eventually
hard black sclerotia (larger and irregular compared to the small round
sclerotia of Southern Blight) embedded in the stem or on the soil.
Affected branches wilt and die above the infection point.

Favourable conditions: Cool, humid conditions, dense canopy with poor
airflow, prolonged leaf wetness, previous host crop debris in the field.

Chemical treatment: Foliar spray of Boscalid or Iprodione at flowering
and again 10-14 days later in high-risk humid seasons.

Organic/cultural treatment: Deep ploughing to bury sclerotia, remove
and destroy infected plant parts, avoid excess canopy density.

Prevention: Crop rotation with non-host crops (cereals), avoid
overcrowded planting, manage field drainage and airflow.
""",

"integrated_disease_management": """# Integrated Disease Management (IDM) Guide for Chilli
General guidance that applies across most chilli diseases and disorders,
useful when symptoms are ambiguous or multiple stresses are suspected.

Field sanitation: Remove and destroy (do not compost) infected plant
debris promptly; disinfect tools between plants when handling suspected
bacterial or fungal infections.

Crop rotation: Avoid planting chilli or other solanaceous crops
(tomato, brinjal/eggplant, potato) in the same field for at least
2-3 years, longer (4+ years) for soil-borne wilts like Fusarium and
Verticillium.

Water management: Prefer drip irrigation over overhead sprinklers to
keep foliage dry; avoid waterlogging which favours bacterial wilt and
Phytophthora blight; maintain consistent moisture to prevent blossom
end rot.

Monitoring: Scout fields weekly; distinguish sudden green wilt
(bacterial wilt) from gradual one-sided yellowing wilt (Fusarium/
Verticillium) by cutting the stem and checking vascular discoloration.

Biological controls: Trichoderma species and Pseudomonas fluorescens
are broadly useful soil bio-control agents against several root and
wilt pathogens; neem-based products help against many insect vectors
that spread viral diseases.

When to escalate: If wilting is rapid and field-wide after heavy rain,
suspect Phytophthora or bacterial wilt and consult local agricultural
extension services immediately, as these can destroy a crop within days.
""",

"fungicide_pesticide_safety": """# Fungicide and Pesticide Safety Guide
General safety practices for any chemical treatment recommended for
chilli disease/pest management.

Personal protection: Wear gloves, mask, and protective clothing when
mixing and spraying; wash hands and exposed skin thoroughly afterward.

Pre-harvest interval: Always observe the pre-harvest interval (PHI)
specified on the product label before harvesting fruit - this varies by
active ingredient, commonly 3-14 days.

Resistance management: Rotate between different fungicide/insecticide
mode-of-action groups rather than repeatedly using the same product, to
avoid pathogens or pests developing resistance.

Mixing and dosage: Always follow the label dosage rate; over-concentration
does not improve control and increases residue risk and cost, while
under-dosage encourages resistance.

Environmental care: Avoid spraying during flowering hours when pollinators
are active where the product is toxic to bees; avoid spray drift into
water bodies; store chemicals in original labelled containers away from
children.

Regulatory note: Product availability and approval vary by country/region
- always confirm a specific active ingredient is locally registered for
chilli/pepper before use, and follow local agricultural extension
guidance.
""",

"organic_treatment_overview": """# Organic and Cultural Treatment Methods Overview
Summary of non-chemical approaches referenced across chilli disease
management, useful for organic growers or as a first response before
chemical intervention.

Neem-based products: Neem oil and neem cake are broadly effective
against many fungal spore-forming pathogens, sap-sucking insect vectors
(aphids, whitefly, thrips), and some mites; a common general-purpose
first response.

Bio-control agents: Trichoderma species (soil and seed treatment) help
suppress several soil-borne fungal pathogens (Fusarium, Sclerotium,
Rhizoctonia); Pseudomonas fluorescens helps against bacterial wilt;
Paecilomyces lilacinus targets root-knot nematodes.

Cultural practices: Crop rotation, field sanitation, proper plant
spacing for airflow, drip irrigation instead of overhead watering,
mulching to stabilize soil moisture and reduce soil-splash spread of
spores, and use of resistant/tolerant varieties are the foundation of
low-input disease prevention.

Physical/mechanical: Yellow sticky traps for whitefly/aphids, blue
sticky traps for thrips, insect-proof nursery netting, reflective
mulches to repel flying pests, and removal/destruction of infected
plant material.

Limitations: Organic methods are generally preventive/suppressive
rather than curative for established severe infections (e.g. advanced
bacterial wilt or Phytophthora blight); early detection and combining
multiple cultural practices gives the best results.
""",
}

for name, content in DOCS.items():
    path = os.path.join(OUT_DIR, f"{name}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

print(f"Wrote {len(DOCS)} knowledge base documents to {OUT_DIR}")
