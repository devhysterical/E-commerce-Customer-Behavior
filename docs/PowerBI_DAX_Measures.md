# Power BI DAX Measures Template

## Key Performance Indicators (KPIs)

### Revenue Measures

```dax
Total Revenue = SUM(sales_data[TotalAmount])

Revenue LY =
CALCULATE(
    [Total Revenue],
    SAMEPERIODLASTYEAR(date_dimension[Date])
)

Revenue Growth =
VAR CurrentRevenue = [Total Revenue]
VAR PreviousRevenue = [Revenue LY]
RETURN
    IF(
        PreviousRevenue = 0,
        BLANK(),
        DIVIDE(CurrentRevenue - PreviousRevenue, PreviousRevenue, 0)
    )

YTD Revenue =
TOTALYTD([Total Revenue], date_dimension[Date])

Revenue 3M MA =
VAR CurrentDate = MAX(date_dimension[Date])
VAR ThreeMonthsAgo = EDATE(CurrentDate, -3)
RETURN
    CALCULATE(
        AVERAGE(monthly_summary[TotalRevenue]),
        DATESBETWEEN(date_dimension[Date], ThreeMonthsAgo, CurrentDate)
    )
```

### Customer Measures

```dax
Total Customers = DISTINCTCOUNT(sales_data[CustomerID])

New Customers =
CALCULATE(
    DISTINCTCOUNT(sales_data[CustomerID]),
    FILTER(
        customers,
        customers[FirstPurchaseDate] >= MIN(date_dimension[Date]) &&
        customers[FirstPurchaseDate] <= MAX(date_dimension[Date])
    )
)

Returning Customers = [Total Customers] - [New Customers]

Customer Retention Rate =
DIVIDE([Returning Customers], [Total Customers], 0)

Average Customer Value =
DIVIDE([Total Revenue], [Total Customers], 0)

Customer Lifetime Value = AVERAGE(customers[TotalSpent])

Active Customers =
VAR LastOrderDate = MAX(sales_data[InvoiceDate])
VAR ThirtyDaysAgo = LastOrderDate - 30
RETURN
    CALCULATE(
        DISTINCTCOUNT(sales_data[CustomerID]),
        sales_data[InvoiceDate] >= ThirtyDaysAgo
    )
```

### Order Measures

```dax
Total Orders = DISTINCTCOUNT(sales_data[InvoiceNo])

Average Order Value =
DIVIDE([Total Revenue], [Total Orders], 0)

Orders per Customer =
DIVIDE([Total Orders], [Total Customers], 0)

Items per Order =
DIVIDE(SUM(sales_data[Quantity]), [Total Orders], 0)

Order Frequency =
VAR TotalDays = DATEDIFF(MIN(sales_data[InvoiceDate]), MAX(sales_data[InvoiceDate]), DAY)
RETURN
    DIVIDE([Total Orders], TotalDays, 0) * 30
```

### Product Measures

```dax
Total Products Sold = SUM(sales_data[Quantity])

Unique Products Sold = DISTINCTCOUNT(sales_data[StockCode])

Product Penetration =
DIVIDE([Unique Products Sold], DISTINCTCOUNT(products[StockCode]), 0)

Top Product Revenue =
VAR TopProduct = TOPN(1, products, [Total Revenue])
RETURN
    CALCULATE([Total Revenue], TopProduct)

ABC A Products Revenue =
CALCULATE([Total Revenue], products[ABCCategory] = "A")

Average Selling Price =
DIVIDE([Total Revenue], [Total Products Sold], 0)
```

## Advanced Analytics Measures

### Cohort Analysis

```dax
Customer Cohort =
FORMAT(RELATED(customers[FirstPurchaseDate]), "YYYY-MM")

Cohort Size =
CALCULATE(
    DISTINCTCOUNT(customers[CustomerID]),
    ALL(date_dimension),
    date_dimension[YearMonth] = [Customer Cohort]
)

Cohort Retention Rate =
DIVIDE(
    DISTINCTCOUNT(sales_data[CustomerID]),
    [Cohort Size],
    0
)

Months Since First Purchase =
VAR FirstPurchaseMonth = RELATED(customers[FirstPurchaseDate])
VAR CurrentMonth = MAX(date_dimension[Date])
RETURN
    DATEDIFF(FirstPurchaseMonth, CurrentMonth, MONTH)
```

### RFM Analysis Measures

```dax
Avg Recency = AVERAGE(rfm_analysis[Recency])
Avg Frequency = AVERAGE(rfm_analysis[Frequency])
Avg Monetary = AVERAGE(rfm_analysis[Monetary])

Champions Count =
CALCULATE(
    DISTINCTCOUNT(rfm_analysis[CustomerID]),
    rfm_analysis[CustomerSegment] = "Champions"
)

At Risk Revenue =
CALCULATE(
    [Total Revenue],
    rfm_analysis[CustomerSegment] = "At Risk"
)

Customer Segment Distribution =
VAR TotalCustomers = DISTINCTCOUNT(rfm_analysis[CustomerID])
VAR SegmentCustomers = DISTINCTCOUNT(rfm_analysis[CustomerID])
RETURN
    DIVIDE(SegmentCustomers, TotalCustomers, 0)
```

### Time-Based Measures

```dax
Same Period Last Year =
CALCULATE(
    [Total Revenue],
    SAMEPERIODLASTYEAR(date_dimension[Date])
)

Previous Month =
CALCULATE(
    [Total Revenue],
    PREVIOUSMONTH(date_dimension[Date])
)

Quarter to Date =
TOTALQTD([Total Revenue], date_dimension[Date])

Weekend Revenue =
CALCULATE(
    [Total Revenue],
    date_dimension[IsWeekend] = TRUE
)

Weekday Revenue =
CALCULATE(
    [Total Revenue],
    date_dimension[IsWeekend] = FALSE
)

Seasonal Index =
VAR CurrentQuarter = MAX(date_dimension[Quarter])
VAR QuarterAvg =
    CALCULATE(
        AVERAGE([Total Revenue]),
        ALL(date_dimension[Quarter]),
        date_dimension[Quarter] = CurrentQuarter
    )
VAR YearlyAvg = AVERAGE([Total Revenue])
RETURN
    DIVIDE(QuarterAvg, YearlyAvg, 1)
```

### Geographic Measures

```dax
Top Country Revenue =
VAR TopCountry = TOPN(1, countries, [Total Revenue])
RETURN
    CALCULATE([Total Revenue], TopCountry)

Country Market Share =
DIVIDE(
    [Total Revenue],
    CALCULATE([Total Revenue], ALL(countries)),
    0
)

International Revenue =
CALCULATE(
    [Total Revenue],
    countries[Country] <> "United Kingdom"
)

Domestic vs International =
VAR DomesticRevenue =
    CALCULATE([Total Revenue], countries[Country] = "United Kingdom")
VAR InternationalRevenue = [International Revenue]
RETURN
    DIVIDE(DomesticRevenue, InternationalRevenue, 0)
```

## Conditional Formatting Measures

### Performance Indicators

```dax
Revenue Growth Color =
VAR GrowthRate = [Revenue Growth]
RETURN
    SWITCH(
        TRUE(),
        GrowthRate >= 0.1, "#4CAF50",    // Green for >10% growth
        GrowthRate >= 0.05, "#FFC107",   // Yellow for 5-10% growth
        GrowthRate >= 0, "#FF9800",      // Orange for 0-5% growth
        "#F44336"                        // Red for negative growth
    )

Customer Segment Color =
VAR Segment = SELECTEDVALUE(rfm_analysis[CustomerSegment])
RETURN
    SWITCH(
        Segment,
        "Champions", "#4CAF50",
        "Loyal Customers", "#8BC34A",
        "Potential Loyalists", "#CDDC39",
        "New Customers", "#FFEB3B",
        "At Risk", "#FF9800",
        "About to Sleep", "#FF5722",
        "Lost", "#F44336",
        "#9E9E9E"
    )
```

### Status Indicators

```dax
Revenue Status =
VAR CurrentRevenue = [Total Revenue]
VAR Target = 1000000  // Set your target
RETURN
    IF(
        CurrentRevenue >= Target * 1.1, "Excellent",
        IF(
            CurrentRevenue >= Target, "Good",
            IF(
                CurrentRevenue >= Target * 0.9, "Warning",
                "Poor"
            )
        )
    )

Customer Health Score =
VAR Recency = SELECTEDVALUE(rfm_analysis[Recency])
VAR Frequency = SELECTEDVALUE(rfm_analysis[Frequency])
VAR Monetary = SELECTEDVALUE(rfm_analysis[Monetary])
VAR Score =
    (5 - ROUND(Recency / 100, 0)) * 0.3 +
    (ROUND(Frequency / 2, 0)) * 0.4 +
    (ROUND(Monetary / 1000, 0)) * 0.3
RETURN
    MIN(MAX(Score, 1), 5)
```

## Utility Measures

### Date Helpers

```dax
Current Month = FORMAT(TODAY(), "MMMM YYYY")

Days in Current Month = DAY(EOMONTH(TODAY(), 0))

Days Elapsed = DAY(TODAY())

Month Progress = DIVIDE([Days Elapsed], [Days in Current Month], 0)

Last Refresh = NOW()
```

### Formatting Helpers

```dax
Revenue Formatted =
VAR Revenue = [Total Revenue]
RETURN
    IF(
        Revenue >= 1000000,
        FORMAT(Revenue / 1000000, "$#,##0.0M"),
        IF(
            Revenue >= 1000,
            FORMAT(Revenue / 1000, "$#,##0K"),
            FORMAT(Revenue, "$#,##0")
        )
    )

Percentage Formatted =
FORMAT([Revenue Growth], "0.0%")

Large Number Format =
VAR Number = [Total Customers]
RETURN
    IF(
        Number >= 1000000,
        FORMAT(Number / 1000000, "#,##0.0M"),
        IF(
            Number >= 1000,
            FORMAT(Number / 1000, "#,##0K"),
            FORMAT(Number, "#,##0")
        )
    )
```

## Quick Intelligence Measures

### Trending

```dax
Is Trending Up =
VAR CurrentValue = [Total Revenue]
VAR PreviousValue = [Previous Month]
RETURN
    CurrentValue > PreviousValue

Trend Arrow =
IF(
    [Is Trending Up],
    "↗️",
    IF(
        [Total Revenue] = [Previous Month],
        "→",
        "↘️"
    )
)

Growth Trend =
VAR Growth = [Revenue Growth]
RETURN
    IF(
        Growth > 0.05, "Strong Growth",
        IF(
            Growth > 0, "Moderate Growth",
            IF(
                Growth = 0, "Flat",
                IF(
                    Growth > -0.05, "Slight Decline",
                    "Significant Decline"
                )
            )
        )
    )
```

### Predictions (Simple)

```dax
Simple Revenue Forecast =
VAR AvgGrowth =
    CALCULATE(
        AVERAGE(monthly_summary[RevenueGrowthRate]),
        REMOVEFILTERS(monthly_summary[YearMonth])
    )
VAR CurrentRevenue = [Total Revenue]
RETURN
    CurrentRevenue * (1 + AvgGrowth / 100)

Estimated Monthly Target =
VAR YearlyTarget = 12000000  // Set your annual target
VAR MonthsRemaining =
    DATEDIFF(TODAY(), DATE(YEAR(TODAY()), 12, 31), MONTH)
VAR RevenueToDate = [YTD Revenue]
RETURN
    DIVIDE(YearlyTarget - RevenueToDate, MonthsRemaining, 0)
```

## How to Use These Measures

1. **Copy the DAX code** for each measure you need
2. **Create a new table** called "\_Measures" in Power BI
3. **Paste the DAX** as new measures in that table
4. **Modify targets and thresholds** according to your business needs
5. **Use in visuals** and cards throughout your dashboards

## Performance Tips

- **Use variables (VAR)** to avoid recalculating the same expression
- **Filter context early** in your calculations
- **Avoid complex nested IF statements** when possible
- **Test with full dataset** to ensure good performance
- **Use SELECTEDVALUE()** when you expect a single value
