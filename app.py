import streamlit as st
import pandas as pd
import plotly.express as px

from core.agent import run_agent
from streamlit_mic_recorder import mic_recorder
from core.voice import transcribe_audio


# =========================================================
# PAGE CONFIG
# =========================================================

st.set_page_config(
    page_title="VoicePilot",
    page_icon="🎙️",
    layout="wide"
)


# =========================================================
# DATASET LOADER
# =========================================================

@st.cache_data
def load_dataset(uploaded_file):

    if uploaded_file.name.lower().endswith(".csv"):

        try:
            return pd.read_csv(
                uploaded_file,
                encoding="utf-8"
            )

        except UnicodeDecodeError:

            uploaded_file.seek(0)

            return pd.read_csv(
                uploaded_file,
                encoding="latin1"
            )

    return pd.read_excel(uploaded_file)


# =========================================================
# HEADER
# =========================================================

st.title("🎙️ VoicePilot")
st.subheader("Autonomous Data Analyst")

st.write(
    "Upload your CSV or Excel dataset and let VoicePilot analyze it."
)


# =========================================================
# FILE UPLOAD
# =========================================================

uploaded_file = st.file_uploader(
    "📁 Upload your dataset",
    type=["csv", "xlsx"]
)


# =========================================================
# MAIN APP
# =========================================================

if uploaded_file is not None:

    # =====================================================
    # LOAD DATASET
    # =====================================================

    df = load_dataset(uploaded_file)

    st.success(
        "✅ Dataset uploaded successfully!"
    )


    # =====================================================
    # DATASET OVERVIEW
    # =====================================================

    st.header("📊 Dataset Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Rows",
            df.shape[0]
        )

    with col2:
        st.metric(
            "Columns",
            df.shape[1]
        )

    with col3:
        st.metric(
            "Missing Values",
            int(df.isnull().sum().sum())
        )

    with col4:
        st.metric(
            "Duplicate Rows",
            int(df.duplicated().sum())
        )


    # =====================================================
    # DATA PREVIEW
    # =====================================================

    st.header("👀 Dataset Preview")

    st.dataframe(
        df.head(10),
        use_container_width=True
    )


    # =====================================================
    # COLUMN INFORMATION
    # =====================================================

    st.header("🧱 Column Information")

    column_info = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str),
        "Missing Values": df.isnull().sum().values,
        "Unique Values": [
            df[col].nunique()
            for col in df.columns
        ]
    })

    st.dataframe(
        column_info,
        use_container_width=True
    )


    # =====================================================
    # DATA QUALITY
    # =====================================================

    st.header("🔍 Data Quality Analysis")

    missing_data = df.isnull().sum()

    missing_data = missing_data[
        missing_data > 0
    ].sort_values(
        ascending=False
    )

    if len(missing_data) == 0:

        st.success(
            "✅ No missing values detected!"
        )

    else:

        st.warning(
            f"⚠️ {len(missing_data)} columns contain missing values."
        )

        missing_df = pd.DataFrame({
            "Column": missing_data.index,
            "Missing Values": missing_data.values,
            "Missing %": (
                missing_data.values /
                len(df) *
                100
            ).round(2)
        })

        st.dataframe(
            missing_df,
            use_container_width=True
        )


    # =====================================================
    # DUPLICATES
    # =====================================================

    duplicate_count = int(
        df.duplicated().sum()
    )

    if duplicate_count == 0:

        st.success(
            "✅ No duplicate rows detected!"
        )

    else:

        st.warning(
            f"⚠️ {duplicate_count} duplicate rows detected."
        )


    # =====================================================
    # COLUMN CLASSIFICATION
    # =====================================================

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns.tolist()

    categorical_columns = df.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()


    st.header("🧠 Column Classification")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("🔢 Numerical Columns")

        if numerical_columns:
            st.write(numerical_columns)
        else:
            st.write(
                "No numerical columns found."
            )

    with col2:

        st.subheader("🔤 Categorical Columns")

        if categorical_columns:
            st.write(categorical_columns)
        else:
            st.write(
                "No categorical columns found."
            )


    # =====================================================
    # STATISTICAL SUMMARY
    # =====================================================

    st.header("📈 Statistical Summary")

    if numerical_columns:

        st.dataframe(
            df[numerical_columns]
            .describe()
            .transpose(),
            use_container_width=True
        )

    else:

        st.info(
            "No numerical columns available."
        )


    # =====================================================
    # AUTOMATIC VISUALIZATIONS
    # =====================================================

    st.header("📊 Automatic Visualizations")


    # -----------------------------------------------------
    # NUMERICAL DISTRIBUTION
    # -----------------------------------------------------

    if numerical_columns:

        selected_column = st.selectbox(
            "Select a numerical column",
            numerical_columns,
            key="numerical_visualization"
        )

        fig = px.histogram(
            df,
            x=selected_column,
            title=f"Distribution of {selected_column}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


    # -----------------------------------------------------
    # CATEGORICAL DISTRIBUTION
    # -----------------------------------------------------

    if categorical_columns:

        selected_category = st.selectbox(
            "Select a categorical column",
            categorical_columns,
            key="categorical_visualization"
        )

        category_counts = (
            df[selected_category]
            .value_counts()
            .reset_index()
        )

        category_counts.columns = [
            selected_category,
            "Count"
        ]

        fig = px.bar(
            category_counts,
            x=selected_category,
            y="Count",
            title=f"Distribution of {selected_category}"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


    # =====================================================
    # AUTONOMOUS AI DATA ANALYST
    # =====================================================

    st.header("🤖 Autonomous AI Data Analyst")

    st.write(
        "Ask questions about your uploaded dataset "
        "using natural language."
    )

    question = st.text_input(
        "💬 Ask your dataset",
        placeholder="Example: What is the total sales?",
        key="text_question"
    )


    if question:

        with st.spinner(
            "🤖 Agent is analyzing your data..."
        ):

            try:

                # =========================================
                # RUN AGENT
                # =========================================

                response = run_agent(
                    df,
                    question
                )


                # =========================================
                # GET RESPONSE
                # =========================================

                tool_plan = response.get(
                    "tool_plan",
                    {}
                )

                result = response.get(
                    "result",
                    None
                )

                insight = response.get(
                    "insight",
                    "Analysis completed successfully."
                )


                # =========================================
                # AGENT DECISION
                # =========================================

                st.subheader(
                    "🧠 Agent Decision"
                )

                tool_name = tool_plan.get(
                    "tool",
                    "Unknown"
                )

                st.write(
                    f"Tool selected: `{tool_name}`"
                )


                # =========================================
                # ANALYSIS RESULT
                # =========================================

                st.subheader(
                    "📊 Analysis Result"
                )

                if result is not None:

                    st.write(result)

                else:

                    st.info(
                        "No analysis result returned."
                    )


                # =========================================
                # AI INSIGHT
                # =========================================

                st.subheader(
                    "💡 AI Insight"
                )

                st.success(
                    insight
                )


                # =========================================
                # DETAILS
                # =========================================

                with st.expander(
                    "🔍 See Analysis Details"
                ):

                    st.write(
                        "### Tool Plan"
                    )

                    st.json(
                        tool_plan
                    )

                    st.write(
                        "### Actual Result"
                    )

                    st.write(
                        result
                    )


            except Exception as e:

                st.error(
                    f"❌ Analysis error: {e}"
                )

                st.exception(e)


    # =====================================================
    # VOICEPILOT
    # =====================================================

   # =========================================================
# VOICEPILOT
# =========================================================

st.header("🎙️ VoicePilot")

st.write(
    "Ask questions about your dataset using your voice."
)


# ---------------------------------------------------------
# MICROPHONE
# ---------------------------------------------------------

audio = mic_recorder(
    start_prompt="🎤 Start Recording",
    stop_prompt="⏹️ Stop Recording",
    just_once=True,
    use_container_width=True,
    format="wav",
    key="voice_recorder"
)


# ---------------------------------------------------------
# PROCESS AUDIO
# ---------------------------------------------------------

if audio:

    audio_bytes = audio.get("bytes")

    if not audio_bytes:

        st.error("❌ No audio data received from microphone.")

    else:

        st.success("🎧 Audio recorded successfully!")

        # -------------------------------------------------
        # PLAY AUDIO
        # -------------------------------------------------

        st.audio(
            audio_bytes,
            format="audio/wav"
        )

        # -------------------------------------------------
        # SPEECH TO TEXT
        # -------------------------------------------------

        with st.spinner(
            "🎧 Converting your voice to text..."
        ):

            try:

                voice_question = transcribe_audio(
                    audio_bytes
                )

            except Exception as e:

                voice_question = ""

                st.error(
                    f"❌ Speech recognition failed: {e}"
                )


        # -------------------------------------------------
        # DISPLAY TRANSCRIPTION
        # -------------------------------------------------

        if voice_question:

            st.success(
                f"📝 You said: **{voice_question}**"
            )

            # -------------------------------------------------
            # RUN AGENT
            # -------------------------------------------------

            with st.spinner(
                "🤖 VoicePilot is analyzing your question..."
            ):

                try:

                    response = run_agent(
                        df,
                        voice_question
                    )

                    # -----------------------------------------
                    # SAFELY READ RESPONSE
                    # -----------------------------------------

                    if not isinstance(response, dict):

                        st.error(
                            "❌ Agent returned an invalid response."
                        )

                    else:

                        tool_plan = response.get(
                            "tool_plan",
                            {}
                        )

                        result = response.get(
                            "result",
                            None
                        )

                        insight = response.get(
                            "insight",
                            "Analysis completed successfully."
                        )

                        # -------------------------------------
                        # AGENT DECISION
                        # -------------------------------------

                        st.subheader(
                            "🧠 Agent Decision"
                        )

                        if isinstance(tool_plan, dict):

                            tool_name = tool_plan.get(
                                "tool",
                                "Unknown"
                            )

                            st.write(
                                f"Tool selected: `{tool_name}`"
                            )

                        else:

                            st.write(
                                "Tool selected: Unknown"
                            )


                        # -------------------------------------
                        # RESULT
                        # -------------------------------------

                        st.subheader(
                            "📊 Analysis Result"
                        )

                        if result is not None:

                            if isinstance(result, pd.DataFrame):

                                st.dataframe(
                                    result,
                                    use_container_width=True
                                )

                            else:

                                st.write(result)

                        else:

                            st.info(
                                "No analysis result returned."
                            )


                        # -------------------------------------
                        # AI INSIGHT
                        # -------------------------------------

                        st.subheader(
                            "💡 AI Insight"
                        )

                        if insight:

                            st.success(
                                insight
                            )


                        # -------------------------------------
                        # DETAILS
                        # -------------------------------------

                        with st.expander(
                            "🔍 See Analysis Details"
                        ):

                            st.write(
                                "### Tool Plan"
                            )

                            st.json(
                                tool_plan
                            )

                            st.write(
                                "### Actual Result"
                            )

                            if isinstance(
                                result,
                                pd.DataFrame
                            ):

                                st.dataframe(
                                    result,
                                    use_container_width=True
                                )

                            else:

                                st.write(result)


                except Exception as e:

                    st.error(
                        f"❌ Agent error: {e}"
                    )

                    st.exception(e)

        else:

            st.warning(
                "⚠️ I couldn't understand your recording. "
                "Please speak clearly and try again."
            )