SCENARIOS_TABLE_DESCRIPTION = """
Table: Scenarios

Purpose:
    Stores scenario configurations and their associated assumptions.
    The stored information includes growth assumptions, traffic forecasts,
    network expansion traffic forecasts, and network configuration
    parameters for different equipment vendors.

Columns:

    Name:
        The name of the scenario.
        This field identifies the scenario and its value is also stored
        inside the JSON document in the Content column.

    Content:
        A text field containing the complete JSON configuration of the
        scenario. The JSON includes traffic models, growth assumptions,
        monthly forecasts, dollar growth assumptions, and vendor-specific
        network configuration parameters.

    Batch:
        Not used by the Network Agent. Its business meaning is not relevant
        to the current implementation.

    ExecutedTime:
        The recorded timestamp associated with the scenario execution.
        The exact business event represented by this timestamp has not
        yet been confirmed.

JSON Structure in Content:

    The Content column contains a nested JSON object with the following
    top-level fields:

    Name:
        The scenario name. Its value must match the Name column.

    Grth1, Grth2, Grth3, Grth4, Grth5:
        Five numeric parameters representing annual network traffic
        growth percentages.

    TrafficModel:
        The standard traffic forecasting model. It contains model inputs
        and monthly traffic forecast results.

    ExpansionTrafficModel:
        A separate traffic forecasting model related to network expansion.
        Its structure is similar to TrafficModel, but the two models
        represent different forecasting contexts.

    DollarGrowthPercentByYear:
        An array containing annual dollar growth percentages used in
        the traffic model.

    VendorSettings:
        Contains network configuration parameters for different vendors.

Traffic Models:

    Both TrafficModel and ExpansionTrafficModel contain two main sections:

    1. Inputs:

        InflationPercentByYear:
            An array of assumed annual inflation percentages.

        AtpuGrowthPercentByYear:
            An array of annual ATPU growth percentages.

        SubscriberGrowthPercentByYear:
            An array of annual data subscriber growth percentages.

        TariffIncreasePercentByMonth:
            A key-value structure containing tariff increase percentages
            for individual months.
            Each key represents a month in YYYYMM format, and its value
            represents the corresponding tariff increase percentage.

    2. MonthlyForecast:

        An array of monthly traffic forecast records.

        Each record contains:

        HorizonMonthNumber:
            The sequential month number within the forecast horizon,
            starting from 1.

        MonthKey:
            The forecast month identifier in YYYYMM format.

        NoNewPriceTrafficPb:
            Forecast traffic under the No New Price scenario.
            The exact meaning and measurement unit of PB have not been
            confirmed.

        ChallengerTrafficPb:
            Traffic forecast produced by the Challenger model,
            measured in petabytes (PB).

        ChallengerVsSimpleRate:
            A numeric rate related to the comparison between the
            Challenger and Simple forecasting models.
            Its exact formula and interpretation have not been confirmed.

Vendor Settings:

    VendorSettings contains configuration parameters for the following
    vendors:

        - nokia
        - huawei
        - ericsson

    Each vendor contains the following fields:

    BH_MIN:
        Minimum value of a parameter related to BH (Busy Hour).

    BH_MAX:
        Maximum value of a parameter related to BH (Busy Hour).

    PRB_UTILIZATION_4G:
        Configured PRB utilization percentage for the 4G network.

    PRB_UTILIZATION_5G:
        Configured PRB utilization percentage for the 5G network.

    EBRNewLoc:
        EBR parameter for new site deployment.
        Its value represents a percentage of new traffic demand.

    DevelopNewlocEscope:
        A bitwise parameter defining the development scope for new
        locations.
        Bit positions represent the following location categories:
            - Bit 1: Metropolitan areas
            - Bit 2: Provincial capitals
            - Bit 3: Cities
            - Bit 4: Other locations

Technology Layer Profiles:

    VendorSettings also contains TechLayerProfiles, which defines
    configuration profiles for the following technology layers:

        - L1
        - L2
        - L3
        - L4
        - L5
        - N1

    Each layer profile contains:

    Priority:
        Numeric priority assigned to the technology layer.

    BW:
        Bandwidth of the technology layer, measured in MHz.

    EBR:
        EBR parameter for the technology layer.
        Its value represents a percentage of new traffic demand.

    SE:
        Spectral Efficiency of the technology layer,
        measured in bit/s/Hz.

    DL_Ratio:
        Configured Downlink ratio for the technology layer.

    DevelopEscope:
        A bitwise parameter defining the development scope of the
        technology layer.
        Bit positions represent the following location categories:
            - Bit 1: Metropolitan areas
            - Bit 2: Provincial capitals
            - Bit 3: Cities
            - Bit 4: Other locations

Important Interpretation Rules:

    1. Content is stored as a JSON string, not as separate relational
       columns. To answer questions about scenario parameters, retrieve
       the Content value for the relevant scenario and parse the JSON.

    2. TrafficModel and ExpansionTrafficModel are separate models.
       Their values must not be mixed when answering questions.

    3. Vendor-specific parameters must be retrieved from the corresponding
       vendor key in VendorSettings.

    4. When a question concerns a specific technology layer, use the
       corresponding layer profile within TechLayerProfiles.

    5. Annual assumption arrays are mapped to calendar years starting
       from Persian year 1406:
           - Array index 0 corresponds to 1406.
           - Array index 1 corresponds to 1407.
           - Subsequent elements correspond to subsequent years.

    6. MonthKey values use the YYYYMM format.

    7. Do not infer business meanings for fields whose definitions have
       not been confirmed.

    8. The JSON structure describes the observed scenario configuration.
       It does not replace business-domain confirmation where definitions
       are still uncertain.

    9. Technology generation mapping:
       - 4G consists of layers L1, L2, L3, L4, and L5.
       - 5G consists of layer N1.
"""


RESULTS_TABLE_DESCRIPTION = """
Table: Results

Purpose:
    Stores scenario results at the site and technology-layer level.
    The records contain information about network configuration,
    traffic, capacity, network expansion, and associated capital
    expenditure (CAPEX).

Columns:

    Id:
        Unique identifier for each row in the Results table.
        Used to distinguish individual result records.
        It does not represent a scenario identifier.

    Scenario:
        Name of the scenario associated with the result.

    SiteCode:
        Telecommunications site code.

    Year:
        Planning or network expansion year.

    Sector:
        Number of sectors at the site.

    Vendor:
        Network equipment vendor.

    Site_ID:
        Site identifier.

    L1800:
        Number of existing 1800 MHz technology layers (L2).

    L2600:
        Number of existing 2600 MHz technology layers (L1).

    L2100:
        Number of existing 2100 MHz technology layers (L3).

    L2300:
        Number of existing 2300 MHz technology layers (L5).

    L900:
        Number of existing 900 MHz technology layers (L4).

    N3500:
        Number of existing 3500 MHz technology layers (N1).

    ADD_Expantion_flag:
        Flag indicating whether the site is subject to expansion.

    ADD_L1800:
        Number of new 1800 MHz layers to be added.

    ADD_L2600:
        Number of new 2600 MHz layers to be added.

    ADD_L2100:
        Number of new 2100 MHz layers to be added.

    ADD_L2300:
        Number of new 2300 MHz layers to be added.

    ADD_L900:
        Number of new 900 MHz layers to be added.

    ADD_N3500:
        Number of new 3500 MHz layers to be added.

    BH_Daily_Ratio:
        Ratio of Busy Hour traffic to daily traffic.

    Total_Current_Hourly_Capacity:
        Total current hourly network capacity.

    CAP_CUR_L1800:
        Current capacity provided by the 1800 MHz band.

    CAP_CUR_L2600:
        Current capacity provided by the 2600 MHz band.

    CAP_CUR_L2100:
        Current capacity provided by the 2100 MHz band.

    CAP_CUR_L2300:
        Current capacity provided by the 2300 MHz band.

    CAP_CUR_L900:
        Current capacity provided by the 900 MHz band.

    CAP_CUR_N3500:
        Current capacity provided by the 3500 MHz band.

    CAP_ADD_L1800:
        Additional capacity provided by the 1800 MHz band.

    CAP_ADD_L2600:
        Additional capacity provided by the 2600 MHz band.

    CAP_ADD_L2100:
        Additional capacity provided by the 2100 MHz band.

    CAP_ADD_L2300:
        Additional capacity provided by the 2300 MHz band.

    CAP_ADD_L900:
        Additional capacity provided by the 900 MHz band.

    CAP_ADD_N3500:
        Additional capacity provided by the 3500 MHz band.

    D_XXXX_GB:
        An indicator representing the traffic volume that is expected
        to be added. Its exact business definition has not been confirmed.

    EBR_Layer:
        Business meaning has not yet been confirmed.

    ebr_unserved_vol_D_GB:
        Business meaning has not yet been confirmed.

    SumDailyVolumeGB:
        Total daily traffic volume, measured in GB.

    AcquiredVolumeGB:
        Business meaning has not yet been confirmed.

    CapacityFinal:
        Final network capacity.

    cur_capex:
        CAPEX associated with the current network configuration.

    add_capex_dollar:
        Additional expansion CAPEX in US dollars.

    add_capex_lcl:
        Additional expansion CAPEX in local currency (Toman).

    CivilWorkPrice:
        Cost of civil works.

    EBR_Capacity:
        Business meaning has not yet been confirmed.

    EBR_Saving_capex_Layers:
        Business meaning has not yet been confirmed.

    EBR_Saving_capex_Civil:
        Business meaning has not yet been confirmed.

    ADD_L1800_capex:
        Cost of adding 1800 MHz layers.

    ADD_L2600_capex:
        Cost of adding 2600 MHz layers.

    ADD_L2100_capex:
        Cost of adding 2100 MHz layers.

    ADD_L2300_capex:
        Cost of adding 2300 MHz layers.

    ADD_L900_capex:
        Cost of adding 900 MHz layers.

    ADD_N3500_capex:
        Cost of adding 3500 MHz layers.

    nthChild:
        Number or ordering of the site within a hierarchical structure.

    Has_Child:
        Indicates whether the site has a child record or child site.

    is_new:
        Indicates whether the site is new or existing.

    NewLoc_unserved_vol_D_GB:
        Unserved traffic volume associated with new locations.

Important Interpretation Rules:

    1. Id is the unique identifier of each row in the Results table.
       It does not represent a scenario identifier.

    2. Scenario identifies the scenario associated with each result.
       Use this field to filter results by scenario name.

    3. Year identifies the planning or expansion year.
       When a question refers to a specific year, filter by this field.

    4. Existing technology-layer counts (L1800, L2600, L2100, L2300,
       L900, N3500) must be distinguished from the corresponding
       additional layer counts (ADD_L1800, ADD_L2600, ADD_L2100,
       ADD_L2300, ADD_L900, ADD_N3500).

    5. Current capacity fields (CAP_CUR_*) must be distinguished from
       additional capacity fields (CAP_ADD_*).

    6. CAPEX fields represent costs associated with the current network,
       expansion, civil works, or individual technology-layer additions,
       according to their respective descriptions.

    7. Do not infer units, formulas, or business meanings for fields
       whose definitions have not been confirmed.

    8. The descriptions in this document are based on the provided
       data dictionary. Fields with unconfirmed meanings must be treated
       as undefined until clarified by the domain expert.

    9. When calculating the total number of added 4G layers,
       sum the following columns:
       ADD_L2600, ADD_L1800, ADD_L2100, ADD_L900, ADD_L2300.

    10. When calculating the total number of added 5G layers,
        use ADD_N3500.
"""