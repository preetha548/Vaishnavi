
import os
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from scipy import stats
from scipy.cluster.hierarchy import linkage, dendrogram
from sklearn.decomposition import PCA
from pandas.plotting import parallel_coordinates

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid")

# =====================================================
# 1. CONFIGURATION
# =====================================================

FILES = {
    "Production": "1_semiconductor_production.csv",
    "AI Hardware": "2_ai_hardware_demand.csv",
    "Trade Supply Chain": "3_semiconductor_trade_supply_chain.csv",
    "Technology Innovation": "4_technology_node_innovation.csv",
    "Geopolitical Risk": "5_geopolitical_risk_sanctions.csv",
    "Supply Chain Disruption": "6_supply_chain_disruption.csv",
    "Market Economics": "7_semiconductor_market_economics.csv"
}

OUTPUT = "Semiconductor_50_Charts"
CHART_DIR = os.path.join(OUTPUT, "Charts")
TABLE_DIR = os.path.join(OUTPUT, "Tables")

os.makedirs(CHART_DIR, exist_ok=True)
os.makedirs(TABLE_DIR, exist_ok=True)

# =====================================================
# 2. LOAD DATASETS
# =====================================================

datasets = {}

for name, filename in FILES.items():

    if os.path.exists(filename):

        df = pd.read_csv(filename)
        df.columns = df.columns.astype(str).str.strip()
        df = df.drop_duplicates()

        datasets[name] = df

        print(f"Loaded {name}: {df.shape}")

    else:
        print("Missing:", filename)

if not datasets:
    raise FileNotFoundError(
        "No CSV datasets found. Keep the seven CSV files "
        "in the same directory as this Python program."
    )

# =====================================================
# 3. PREPROCESSING
# =====================================================

for name, df in datasets.items():

    for col in df.columns:

        if df[col].dtype == "object":

            converted = pd.to_numeric(
                df[col], errors="coerce"
            )

            if converted.notna().mean() >= 0.8:
                df[col] = converted

    datasets[name] = df

# =====================================================
# 4. HELPER FUNCTIONS
# =====================================================

def get_numeric(df):

    result = df.select_dtypes(include=np.number).copy()

    result = result.replace([np.inf, -np.inf], np.nan)

    result = result.dropna(axis=1, how="all")

    return result


def get_category(df, numeric):

    cats = list(
        df.select_dtypes(
            include=["object", "category"]
        ).columns
    )

    if cats:
        return df[cats[0]].fillna("Missing").astype(str)

    if len(numeric.columns):
        return pd.cut(
            numeric.iloc[:, 0],
            bins=min(5, max(2, numeric.iloc[:, 0].nunique())),
            duplicates="drop"
        ).astype(str)

    return pd.Series(["All"] * len(df), index=df.index)


def get_values(df, numeric):

    if len(numeric.columns):
        return numeric.iloc[:, 0].dropna()

    return pd.Series(np.arange(len(df)))


def get_xy(df, numeric):

    if len(numeric.columns) >= 2:
        return numeric.iloc[:, 0], numeric.iloc[:, 1]

    if len(numeric.columns) == 1:
        return np.arange(len(numeric)), numeric.iloc[:, 0]

    return np.arange(len(df)), np.arange(len(df))


def save_plot(number, title):

    plt.suptitle(title, fontsize=13, fontweight="bold")

    plt.tight_layout()

    filename = f"Chart_{number:02d}.png"

    plt.savefig(
        os.path.join(CHART_DIR, filename),
        dpi=160,
        bbox_inches="tight"
    )

    plt.close("all")

    print(f"Chart {number:02d}: {title}")


# =====================================================
# 5. GENERATE 50 DIFFERENT CHART TYPES
# =====================================================

def generate_chart(df, number, dataset_name):

    numeric = get_numeric(df)
    values = get_values(df, numeric)
    x, y = get_xy(df, numeric)
    category = get_category(df, numeric)

    nums = list(numeric.columns)

    title = f"{number}. {dataset_name}"

    plt.figure(figsize=(10, 6))

    # -------------------------------------------------
    # 1. HISTOGRAM
    # -------------------------------------------------

    if number == 1:

        sns.histplot(values, bins=30, kde=True)

        title += " - Histogram"

    # -------------------------------------------------
    # 2. KDE DISTRIBUTION
    # -------------------------------------------------

    elif number == 2:

        sns.kdeplot(values, fill=True)

        title += " - KDE Distribution"

    # -------------------------------------------------
    # 3. BOX PLOT
    # -------------------------------------------------

    elif number == 3:

        sns.boxplot(y=values)

        title += " - Box Plot"

    # -------------------------------------------------
    # 4. VIOLIN PLOT
    # -------------------------------------------------

    elif number == 4:

        sns.violinplot(y=values)

        title += " - Violin Plot"

    # -------------------------------------------------
    # 5. STRIP PLOT
    # -------------------------------------------------

    elif number == 5:

        sns.stripplot(y=values.sample(
            min(len(values), 5000), random_state=42
        ))

        title += " - Strip Plot"

    # -------------------------------------------------
    # 6. SWARM PLOT
    # -------------------------------------------------

    elif number == 6:

        sns.swarmplot(
            y=values.sample(
                min(len(values), 300), random_state=42
            )
        )

        title += " - Swarm Plot"

    # -------------------------------------------------
    # 7. ECDF PLOT
    # -------------------------------------------------

    elif number == 7:

        sns.ecdfplot(values)

        title += " - Empirical CDF"

    # -------------------------------------------------
    # 8. RUG PLOT
    # -------------------------------------------------

    elif number == 8:

        sns.rugplot(x=values.sample(
            min(len(values), 3000), random_state=42
        ))

        title += " - Rug Plot"

    # -------------------------------------------------
    # 9. SCATTER PLOT
    # -------------------------------------------------

    elif number == 9:

        sns.scatterplot(x=x, y=y, alpha=0.6)

        title += " - Scatter Plot"

    # -------------------------------------------------
    # 10. REGRESSION PLOT
    # -------------------------------------------------

    elif number == 10:

        sns.regplot(
            x=x,
            y=y,
            scatter_kws={"alpha": 0.5}
        )

        title += " - Regression Plot"

    # -------------------------------------------------
    # 11. HEXBIN PLOT
    # -------------------------------------------------

    elif number == 11:

        plt.hexbin(x, y, gridsize=25, cmap="viridis")

        plt.colorbar(label="Observation Count")

        title += " - Hexbin Plot"

    # -------------------------------------------------
    # 12. 2D HISTOGRAM
    # -------------------------------------------------

    elif number == 12:

        plt.hist2d(x, y, bins=25, cmap="plasma")

        plt.colorbar(label="Frequency")

        title += " - Two Dimensional Histogram"

    # -------------------------------------------------
    # 13. JOINT DISTRIBUTION
    # -------------------------------------------------

    elif number == 13:

        sns.jointplot(
            x=x,
            y=y,
            kind="scatter",
            height=7
        )

        plt.savefig(
            os.path.join(CHART_DIR, "Chart_13.png"),
            dpi=160,
            bbox_inches="tight"
        )

        plt.close("all")

        print("Chart 13: Joint Distribution")

        return

    # -------------------------------------------------
    # 14. BUBBLE CHART
    # -------------------------------------------------

    elif number == 14:

        sizes = np.abs(np.asarray(y, dtype=float))

        sizes = 20 + 500 * (
            sizes / (sizes.max() + 1e-9)
        )

        plt.scatter(
            x, y,
            s=sizes,
            alpha=0.5
        )

        title += " - Bubble Chart"

    # -------------------------------------------------
    # 15. 3D SCATTER
    # -------------------------------------------------

    elif number == 15:

        plt.close()

        fig = plt.figure(figsize=(10, 7))

        ax = fig.add_subplot(111, projection="3d")

        z = numeric.iloc[:, 2] if len(nums) >= 3 else np.arange(len(x))

        ax.scatter(x, y, z, alpha=0.6)

        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_zlabel("Z")

        ax.set_title(title + " - 3D Scatter")

        fig.savefig(
            os.path.join(CHART_DIR, "Chart_15.png"),
            dpi=160
        )

        plt.close(fig)

        print("Chart 15: 3D Scatter")

        return

    # -------------------------------------------------
    # 16. CORRELATION HEATMAP
    # -------------------------------------------------

    elif number == 16:

        if len(nums) >= 2:

            sns.heatmap(
                numeric.corr(),
                annot=True,
                cmap="coolwarm",
                fmt=".2f"
            )

        else:

            plt.text(0.5, 0.5, "Insufficient numeric columns",
                     ha="center")

        title += " - Correlation Heatmap"

    # -------------------------------------------------
    # 17. CLUSTERED HEATMAP
    # -------------------------------------------------

    elif number == 17:

        plt.close()

        if len(nums) >= 2 and len(numeric) >= 3:

            sample = numeric.sample(
                min(len(numeric), 100),
                random_state=42
            )

            grid = sns.clustermap(
                sample.corr(),
                cmap="viridis",
                figsize=(9, 8)
            )

            grid.fig.suptitle(
                title + " - Clustered Heatmap"
            )

            grid.fig.savefig(
                os.path.join(CHART_DIR, "Chart_17.png"),
                dpi=160
            )

            plt.close("all")

        else:

            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, "Insufficient numeric columns",
                     ha="center")
            save_plot(number, title + " - Clustered Heatmap")
            
        print("Chart 17: Clustered Heatmap")

        return

    # -------------------------------------------------
    # 18. PAIR PLOT
    # -------------------------------------------------

    elif number == 18:

        plt.close()

        if len(nums) >= 2:

            sample = numeric[nums[:5]].sample(
                min(len(numeric), 300),
                random_state=42
            )

            grid = sns.pairplot(sample)

            grid.figure.savefig(
                os.path.join(CHART_DIR, "Chart_18.png"),
                dpi=130
            )

        else:

            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, "Insufficient numeric columns",
                     ha="center")
            save_plot(number, title + " - Pair Plot")

        plt.close("all")

        print("Chart 18: Pair Plot")

        return

    # -------------------------------------------------
    # 19. SCATTER MATRIX
    # -------------------------------------------------

    elif number == 19:

        plt.close()

        if len(nums) >= 2:

            pd.plotting.scatter_matrix(
                numeric[nums[:5]].sample(
                    min(len(numeric), 300),
                    random_state=42
                ),
                figsize=(11, 9),
                diagonal="hist"
            )

            plt.savefig(
                os.path.join(CHART_DIR, "Chart_19.png"),
                dpi=130
            )

        else:

            plt.figure(figsize=(10, 6))
            plt.text(0.5, 0.5, "Insufficient numeric columns",
                     ha="center")
            save_plot(number, title + " - Scatter Matrix")

        plt.close("all")

        print("Chart 19: Scatter Matrix")

        return

    # -------------------------------------------------
    # 20. PARALLEL COORDINATES
    # -------------------------------------------------

    elif number == 20:

        if len(nums) >= 2:

            temp = numeric[nums[:5]].copy()

            temp = (
                (temp - temp.min()) /
                (temp.max() - temp.min()).replace(0, 1)
            )

            temp["Group"] = category.loc[temp.index].astype(str)

            temp = temp.head(100)

            parallel_coordinates(
                temp,
                "Group",
                alpha=0.4
            )

        else:

            plt.plot(values)

        title += " - Parallel Coordinates"

    # -------------------------------------------------
    # 21. ANDREWS CURVES
    # -------------------------------------------------

    elif number == 21:

        if len(nums) >= 2:

            temp = numeric[nums[:5]].copy()

            temp = (
                (temp - temp.mean()) /
                temp.std().replace(0, 1)
            )

            temp["Group"] = category.loc[temp.index].astype(str)

            pd.plotting.andrews_curves(
                temp.head(100),
                "Group"
            )

        else:

            plt.plot(values)

        title += " - Andrews Curves"

    # -------------------------------------------------
    # 22. RADAR CHART
    # -------------------------------------------------

    elif number == 22:

        cols = numeric.mean().head(8)

        angles = np.linspace(
            0, 2 * np.pi, len(cols), endpoint=False
        )

        vals = cols.values

        ax = plt.subplot(111, polar=True)

        ax.plot(
            np.append(angles, angles[0]),
            np.append(vals, vals[0]),
            marker="o"
        )

        ax.fill(
            np.append(angles, angles[0]),
            np.append(vals, vals[0]),
            alpha=0.2
        )

        ax.set_xticks(angles)
        ax.set_xticklabels(cols.index)

        title += " - Radar Chart"

    # -------------------------------------------------
    # 23. VERTICAL BAR CHART
    # -------------------------------------------------

    elif number == 23:

        counts = category.value_counts().head(15)

        sns.barplot(
            x=counts.index,
            y=counts.values
        )

        plt.xticks(rotation=45)

        title += " - Category Bar Chart"

    # -------------------------------------------------
    # 24. HORIZONTAL BAR CHART
    # -------------------------------------------------

    elif number == 24:

        counts = category.value_counts().head(15)

        plt.barh(
            counts.index[::-1],
            counts.values[::-1]
        )

        title += " - Horizontal Bar Chart"

    # -------------------------------------------------
    # 25. LOLLIPOP CHART
    # -------------------------------------------------

    elif number == 25:

        counts = category.value_counts().head(15)

        plt.hlines(
            y=counts.index,
            xmin=0,
            xmax=counts.values
        )

        plt.scatter(
            counts.values,
            counts.index,
            s=60
        )

        title += " - Lollipop Chart"

    # -------------------------------------------------
    # 26. PIE CHART
    # -------------------------------------------------

    elif number == 26:

        counts = category.value_counts().head(8)

        plt.pie(
            counts.values,
            labels=counts.index,
            autopct="%1.1f%%",
            startangle=90
        )

        title += " - Pie Chart"

    # -------------------------------------------------
    # 27. DONUT CHART
    # -------------------------------------------------

    elif number == 27:

        counts = category.value_counts().head(8)

        plt.pie(
            counts.values,
            labels=counts.index,
            autopct="%1.1f%%",
            wedgeprops={"width": 0.4}
        )

        title += " - Donut Chart"

    # -------------------------------------------------
    # 28. STACKED BAR CHART
    # -------------------------------------------------

    elif number == 28:

        if len(df.select_dtypes(include="object").columns) >= 2:

            cats = list(
                df.select_dtypes(include="object").columns
            )

            table = pd.crosstab(
                df[cats[0]],
                df[cats[1]]
            ).head(12)

            table.plot(
                kind="bar",
                stacked=True,
                ax=plt.gca()
            )

            plt.xticks(rotation=40)

        else:

            counts = category.value_counts().head(10)
            plt.bar(counts.index, counts.values)

        title += " - Stacked Bar Chart"

    # -------------------------------------------------
    # 29. GROUPED BAR CHART
    # -------------------------------------------------

    elif number == 29:

        if len(df.select_dtypes(include="object").columns) >= 2:

            cats = list(
                df.select_dtypes(include="object").columns
            )

            table = pd.crosstab(
                df[cats[0]],
                df[cats[1]]
            ).head(10)

            table.plot(
                kind="bar",
                ax=plt.gca()
            )

            plt.xticks(rotation=40)

        else:

            counts = category.value_counts().head(10)
            plt.bar(counts.index, counts.values)

        title += " - Grouped Bar Chart"

    # -------------------------------------------------
    # 30. AREA CHART
    # -------------------------------------------------

    elif number == 30:

        plt.fill_between(
            np.arange(len(values)),
            values.values,
            alpha=0.5
        )

        title += " - Area Chart"

    # -------------------------------------------------
    # 31. LINE CHART
    # -------------------------------------------------

    elif number == 31:

        plt.plot(
            np.arange(len(values)),
            values.values,
            marker="o",
            markersize=3
        )

        title += " - Line Chart"

    # -------------------------------------------------
    # 32. STEP CHART
    # -------------------------------------------------

    elif number == 32:

        plt.step(
            np.arange(len(values)),
            values.values,
            where="mid"
        )

        title += " - Step Chart"

    # -------------------------------------------------
    # 33. ROLLING AVERAGE
    # -------------------------------------------------

    elif number == 33:

        rolling = values.rolling(
            window=max(2, min(10, len(values) // 5)),
            min_periods=1
        ).mean()

        plt.plot(values.values, alpha=0.4, label="Original")
        plt.plot(rolling.values, linewidth=2, label="Rolling Mean")

        plt.legend()

        title += " - Rolling Average"

    # -------------------------------------------------
    # 34. CUMULATIVE SUM
    # -------------------------------------------------

    elif number == 34:

        plt.plot(
            values.reset_index(drop=True).cumsum()
        )

        title += " - Cumulative Sum"

    # -------------------------------------------------
    # 35. SLOPE CHART
    # -------------------------------------------------

    elif number == 35:

        temp = df.copy()

        temp["_value"] = values

        temp["_group"] = category

        grouped = temp.groupby("_group")["_value"].mean().head(10)

        for label, val in grouped.items():

            plt.plot(
                [0, 1],
                [val, val],
                marker="o",
                label=str(label)
            )

        plt.xticks([0, 1], ["Start", "End"])
        plt.legend(fontsize=7)

        title += " - Slope Comparison"

    # -------------------------------------------------
    # 36. ERROR BAR CHART
    # -------------------------------------------------

    elif number == 36:

        grouped = pd.DataFrame({
            "category": category,
            "value": values
        }).groupby("category")["value"].agg(
            ["mean", "std"]
        ).head(12)

        plt.errorbar(
            range(len(grouped)),
            grouped["mean"],
            yerr=grouped["std"].fillna(0),
            fmt="o",
            capsize=5
        )

        plt.xticks(
            range(len(grouped)),
            grouped.index,
            rotation=40
        )

        title += " - Error Bar Chart"

    # -------------------------------------------------
    # 37. WATERFALL CHART
    # -------------------------------------------------

    elif number == 37:

        vals = values.head(15).to_numpy()

        if len(vals) == 0:
            vals = np.array([0])

        starts = np.concatenate(([0], np.cumsum(vals)[:-1]))

        plt.bar(
            range(len(vals)),
            vals,
            bottom=starts
        )

        plt.axhline(0, linewidth=0.8)

        title += " - Waterfall Chart"

    # -------------------------------------------------
    # 38. PARETO CHART
    # -------------------------------------------------

    elif number == 38:

        counts = category.value_counts().head(15)

        cumulative = counts.cumsum() / counts.sum() * 100

        ax = plt.gca()

        ax.bar(counts.index, counts.values)

        ax.tick_params(axis="x", rotation=40)

        ax2 = ax.twinx()

        ax2.plot(
            counts.index,
            cumulative.values,
            color="red",
            marker="o"
        )

        ax2.set_ylabel("Cumulative Percentage")

        title += " - Pareto Analysis"

    # -------------------------------------------------
    # 39. MISSING VALUE HEATMAP
    # -------------------------------------------------

    elif number == 39:

        sample = df.head(100)

        sns.heatmap(
            sample.isnull(),
            cmap="viridis",
            cbar=False
        )

        title += " - Missing Value Pattern"

    # -------------------------------------------------
    # 40. DENDROGRAM
    # -------------------------------------------------

    elif number == 40:

        if len(nums) >= 2 and len(numeric) >= 3:

            sample = numeric[nums[:5]].dropna().head(100)

            if len(sample) >= 3:

                tree = linkage(sample, method="ward")

                dendrogram(
                    tree,
                    truncate_mode="lastp",
                    p=20
                )

            else:

                plt.hist(values)

        else:

            plt.hist(values)

        title += " - Hierarchical Clustering Dendrogram"

    # -------------------------------------------------
    # 41. PCA SCATTER PLOT
    # -------------------------------------------------

    elif number == 41:

        if len(nums) >= 2:

            sample = numeric[nums].dropna()

            if len(sample) >= 2:

                sample = sample.head(500)

                std = sample.std().replace(0, 1)

                scaled = (sample - sample.mean()) / std

                pca = PCA(n_components=2)

                transformed = pca.fit_transform(scaled)

                plt.scatter(
                    transformed[:, 0],
                    transformed[:, 1],
                    alpha=0.6
                )

                plt.xlabel("Principal Component 1")
                plt.ylabel("Principal Component 2")

            else:

                plt.hist(values)

        else:

            plt.hist(values)

        title += " - PCA Analysis"

    # -------------------------------------------------
    # 42. LAG PLOT
    # -------------------------------------------------

    elif number == 42:

        pd.plotting.lag_plot(values)

        title += " - Lag Plot"

    # -------------------------------------------------
    # 43. AUTOCORRELATION
    # -------------------------------------------------

    elif number == 43:

        pd.plotting.autocorrelation_plot(values)

        title += " - Autocorrelation"

    # -------------------------------------------------
    # 44. Q-Q PLOT
    # -------------------------------------------------

    elif number == 44:

        stats.probplot(
            values,
            dist="norm",
            plot=plt
        )

        title += " - Normal Q-Q Plot"

    # -------------------------------------------------
    # 45. QUANTILE COMPARISON
    # -------------------------------------------------

    elif number == 45:

        quantiles = np.linspace(0, 1, 100)

        q1 = values.quantile(quantiles)

        plt.plot(
            quantiles,
            q1,
            marker=".",
            label="Dataset Quantiles"
        )

        plt.xlabel("Quantile")
        plt.ylabel("Value")

        plt.legend()

        title += " - Quantile Analysis"

    # -------------------------------------------------
    # 46. RANK PLOT
    # -------------------------------------------------

    elif number == 46:

        ranked = values.sort_values(ascending=False).reset_index(
            drop=True
        )

        plt.plot(
            ranked,
            marker=".",
            linewidth=1
        )

        plt.xlabel("Rank")
        plt.ylabel("Value")

        title += " - Ranked Values"

    # -------------------------------------------------
    # 47. DENSITY CONTOUR
    # -------------------------------------------------

    elif number == 47:

        if len(nums) >= 2:

            sns.kdeplot(
                x=x,
                y=y,
                fill=True,
                levels=10,
                cmap="mako"
            )

        else:

            sns.kdeplot(values, fill=True)

        title += " - Density Contour"

    # -------------------------------------------------
    # 48. BOXPLOT BY CATEGORY
    # -------------------------------------------------

    elif number == 48:

        temp = pd.DataFrame({
            "Category": category,
            "Value": values
        })

        top = temp["Category"].value_counts().head(10).index

        temp = temp[temp["Category"].isin(top)]

        sns.boxenplot(
            data=temp,
            x="Category",
            y="Value"
        )

        plt.xticks(rotation=40)

        title += " - Category Boxen Plot"

    # -------------------------------------------------
    # 49. HEXBIN DENSITY
    # -------------------------------------------------

    elif number == 49:

        plt.hexbin(
            x,
            y,
            gridsize=40,
            bins="log",
            cmap="inferno"
        )

        plt.colorbar(label="Log Density")

        title += " - Log Density Hexbin"

    # -------------------------------------------------
    # 50. DISTRIBUTION COMPARISON
    # -------------------------------------------------

    elif number == 50:

        if len(nums) >= 2:

            sns.kdeplot(
                data=numeric[nums[:5]],
                common_norm=False
            )

            plt.legend(
                nums[:5],
                fontsize=8
            )

        else:

            sns.histplot(values, kde=True)

        title += " - Multiple Feature Distribution Comparison"

    # Save the chart

    save_plot(number, title)


# =====================================================
# 6. GENERATE ALL 50 CHARTS
# =====================================================

print("\nGENERATING 50 UNIQUE CHARTS")
print("=" * 60)

dataset_list = list(datasets.items())

for number in range(1, 51):

    dataset_name, df = dataset_list[
        (number - 1) % len(dataset_list)
    ]

    try:

        generate_chart(
            df,
            number,
            dataset_name
        )

    except Exception as error:

        plt.close("all")

        print(
            f"Chart {number} encountered an issue: {error}"
        )

        plt.figure(figsize=(10, 6))

        plt.text(
            0.5,
            0.5,
            f"{dataset_name}\n"
            f"Chart {number}\n"
            "Insufficient or unsuitable data for this chart",
            ha="center",
            va="center"
        )

        save_plot(
            number,
            f"{number}. {dataset_name} - Data Overview"
        )


# =====================================================
# 7. EXPORT DATASET STATISTICS
# =====================================================

summary = []

for name, df in datasets.items():

    summary.append({
        "Dataset": name,
        "Total Rows": len(df),
        "Total Columns": len(df.columns),
        "Numeric Columns": len(get_numeric(df).columns),
        "Missing Values": int(df.isnull().sum().sum()),
        "Duplicate Records": int(df.duplicated().sum())
    })

    df.describe(include="all").transpose().to_csv(
        os.path.join(
            TABLE_DIR,
            name.replace(" ", "_") + "_statistics.csv"
        )
    )

summary_df = pd.DataFrame(summary)

summary_df.to_csv(
    os.path.join(
        TABLE_DIR,
        "overall_dataset_summary.csv"
    ),
    index=False
)

# =====================================================
# 8. FINAL REPORT
# =====================================================

with open(
    os.path.join(OUTPUT, "final_report.txt"),
    "w",
    encoding="utf-8"
) as f:

    f.write("SEMICONDUCTOR INDUSTRY DATA ANALYSIS\n")
    f.write("=" * 60 + "\n\n")

    f.write("DATASET SUMMARY\n")
    f.write(summary_df.to_string(index=False))

    f.write("\n\nCHARTS GENERATED: 50\n")

    f.write("\nDATASET DETAILS\n")

    for name, df in datasets.items():

        f.write("\n\n" + name + "\n")
        f.write("-" * 40 + "\n")

        f.write(
            "Columns: " +
            ", ".join(df.columns.astype(str))
        )

        f.write(
            "\n\nMissing Values:\n" +
            df.isnull().sum().to_string()
        )

print("\n" + "=" * 60)
print("SEMICONDUCTOR ANALYSIS COMPLETED")
print("=" * 60)

print("Datasets Loaded:", len(datasets))
print("Charts Requested: 50")
print("Output Directory:", OUTPUT)
print("Chart Directory:", CHART_DIR)
print("Table Directory:", TABLE_DIR)

print("\nDataset Summary:")
print(summary_df.to_string(index=False))

print("\nAll 50 chart files have been processed.")

