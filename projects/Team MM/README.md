# Checkout basket lab

[GitHub repository](https://github.com/MaxRoiron/cau-checkout-basket-lab)

Which grocery product should occupy one checkout suggestion slot? Compare global popularity, local popularity a local co-purchase rule and market-specific item cosine CF using 900 synthetic course transactions.

## Run

Open Demo.html in any modern browser. The page bundles the trained model and evaluation results. Choose a market, toggle products and switch the ranking method. The displayed score is a relative ranking signal. For TX00780 select AE_Dubai, Milk and Mineral_Water. Dates should rank first with Market + basket, while Rice leads with Market popularity.

To regenerate the analysis in the extracted project folder, use Python 3.10 or newer (tested with Python 3.12). No pip packages or network access are required.

    python3 analyze.py
    python3 checkout.py
    python3 checkout.py AE_Dubai Milk Mineral_Water
    python3 checkout.py FR_Paris Bread Chicken Sandwich

The second command shows the catalog and available market codes. The first command rebuilds results/ and Demo.html from data/course_baskets.xlsx and interface.html. The workbook is the local teaching dataset, renamed for the project. Use it within the course; external reuse permissions were not verified.

## Deliverables and evidence

- slides/Week12_Proposal.pdf and slides/Week15_Results.pdf are the two presentation handouts. The matching Week15_Results.pptx is editable.
- Final_Report.pdf describes the business question, data, split, scores, errors, uncertainty, decision and limitations. Demo.mp4 is a narrated recording of real command-line outputs on three inputs, followed by the evaluation table.
- analyze.py contains the workbook reader, checks, split, training, scoring and stratified paired bootstrap. checkout.py exposes the same fitted rankings on the command line. interface.html is the browser template.
- results/split.csv lists the train/test assignment for every transaction. predictions.csv records every mask and method, top item and hidden-item rank. basket_scores.csv aggregates masks equally within each transaction. metrics.csv aggregates transactions equally within each market and overall. model.json contains training counts and summary evidence.
- Team_Workspace.md records proposed responsibilities, handoffs, deliverables and access status. Max Roiron leads implementation and presentation. Mouhamed Douina owns the data and evaluation. Record actual reviews before submitting.

## Dataset

The Transactions tab is the only input. Transaction_ID is a synthetic identifier; Market_ID is a simulated store market. Basket_Items, Basket_Size and the 22 binary item flags must agree. Each of the six markets contributes 150 transactions. The workbook includes simulated baseline/event periods and no transaction timestamp; reporting is cross-sectional. No real customer identifiers, protected characteristics, margin or offer-response labels enter the model.

## 1 December project review

The additional lecture is preserved in ../Course_Materials/Dec01_Project_Review_and_Expert_Recommendation.pdf. The service journey, course connection, novelty and revised ranking metrics appear in Final_Report.pdf pp. 5–6 and in the updated slides/Week15_Results.pdf pp. 1–7. Feedback_Log.md maps each class-wide request to evidence and records the team’s confirmation that no individual feedback was received. Expert_Extension.md states what user data and validation would be needed for expertise-aware recommendation.

metrics.csv now includes Recall@1 (hit1), Recall@3 (hit3), Precision@3, NDCG@3, mean reciprocal rank and catalog coverage@3. With exactly one hidden relevant product in each mask, Precision@3 is Recall@3 / 3 and NDCG@3 is 1/log2(rank+1) for hits in the first three. Each metric averages masks within a basket before averaging baskets. Coverage counts distinct top-three suggestions over all masks of the selected test group, divided by the full 22-product catalog. The coverage measure therefore depends on this mask-based evaluation design.

## Reproduce the additional comparison

Running analyze.py also compares market-specific item cosine CF, exports all ordered top-three suggestions and produces results/smoothing_validation.csv from a 576/144 split inside the 720 training baskets. See page 7 of the report. Run python3 verify.py to independently reconstruct the ranking metrics from the saved traces and check the test partition.

## Checks

After rebuilding, run python3 verify.py to audit the held-out partition, masked inputs, rankings and all 28 summary rows. For an additional check with Node.js installed, run node verify_interface.cjs. It executes the JavaScript embedded in Demo.html against lightweight DOM controls and compares all three suggestions with the exported Python rankings on all 2,668 case/method combinations. Node.js is optional for using the demo.
