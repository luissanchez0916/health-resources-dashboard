# =============================================================================
# data_processing.R
# TFG - Global Health Resources Dashboard
# Description: Loads, cleans and transforms the raw World Bank dataset
#              into a structured CSV ready for the Streamlit application.
# Input:  data/raw/Data_clean.csv
# Output: data/processed/health_resources.csv
# =============================================================================

library(tidyverse)

# =============================================================================
# 1. LOAD DATA
# =============================================================================

df <- read.csv("data/raw/Data_f.csv")


# =============================================================================
# 2. RESHAPE: Wide format (years as columns) → Long format
# =============================================================================

df_long <- df %>%
  pivot_longer(
    cols = starts_with("X"),
    names_to = "year",
    values_to = "value"
  )

# Extract numeric year from column names (e.g. "X2000..YR2000." → 2000)
df_long <- df_long %>%
  mutate(year = as.numeric(substr(year, 2, 5)))


# =============================================================================
# 3. CLEAN DATA
# =============================================================================

# Keep only years from 2000 onwards
df_long <- df_long %>%
  filter(year >= 2000)


# =============================================================================
# 4. RESHAPE: Long format → Wide format (indicators as columns)
# =============================================================================

df_final <- df_long %>%
  select(
    country_name = Country.Name,
    country_code = Country.Code,
    indicator    = Series.Name,
    year,
    value
  ) %>%
  pivot_wider(
    names_from  = indicator,
    values_from = value
  )


# =============================================================================
# 5. RENAME INDICATORS
# =============================================================================

df_final <- df_final %>%
  rename(
    physicians_per_1000 = `Physicians (per 1,000 people)`,
    beds_per_1000       = `Hospital beds (per 1,000 people)`,
    nurses_per_1000     = `Nurses and midwives (per 1,000 people)`,
    health_exp_pc       = `Current health expenditure per capita (current US$)`,
    population          = `Population, total`
  )


# =============================================================================
# 6. ROUND VALUES
# =============================================================================

df_final <- df_final %>%
  mutate(across(c(beds_per_1000, physicians_per_1000, nurses_per_1000),
                ~ round(., 1))) %>%
  mutate(health_exp_pc = round(health_exp_pc, 0))


# =============================================================================
# 7. QUALITY CHECK
# =============================================================================

cat(">>> Column names:\n")
print(names(df_final))

cat("\n>>> Countries and year range:\n")
df_final %>%
  summarise(
    n_countries = n_distinct(country_code),
    year_min    = min(year, na.rm = TRUE),
    year_max    = max(year, na.rm = TRUE)
  ) %>%
  print()

cat("\n>>> Missing values per indicator:\n")
df_final %>%
  summarise(across(where(is.numeric), ~ sum(is.na(.)))) %>%
  print()

cat("\n>>> Missing values per country:\n")
df_final %>%
  group_by(country_code, country_name) %>%
  summarise(
    across(where(is.numeric), ~ sum(is.na(.)), .names = "NA_{.col}"),
    .groups = "drop"
  ) %>%
  print(n = Inf)


# =============================================================================
# 8. EXPORT FINAL CSV
# =============================================================================

write_csv(df_final, "data/processed/health_resources.csv")
cat("\n>>> Exported successfully to data/processed/health_resources.csv\n")