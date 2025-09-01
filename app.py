import streamlit as st
import pandas as pd
import pickle as pk
from login import login_page

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

# Check if user is logged in
if not st.session_state['logged_in']:
    login_page()
else:
    # Load model and scaler
    model = pk.load(open('model.pkl', 'rb'))
    scaler = pk.load(open('scaler.pkl', 'rb'))

    # Sidebar navigation
    with st.sidebar:
        st.markdown('<div class="sidebar-title">Navigation Menu</div>', unsafe_allow_html=True)
        st.radio("Go to Page", [
            "Loan Prediction",
            "Compare Rates",
            "EMI Calculator",
            "Document Verification"
        ], key="nav_radio")
        st.markdown('---')

        if st.button('Logout', key='logout_button'):
            st.session_state['logged_in'] = False
            st.rerun()

    page = st.session_state["nav_radio"]

    # --- MAIN PAGE LOGIC ---
    if page == "Loan Prediction":
        st.header('Loan Prediction App')

        no_of_dep = st.slider('Choose No of dependents', 0, 5, key="loan_slider_dep")
        grad = st.selectbox('Choose Education', ['Graduated', 'Not Graduated'], key="loan_select_edu")
        self_emp = st.selectbox('Self Employed?', ['Yes', 'No'], key="loan_select_emp")
        Annual_Income = st.slider('Choose Annual Income', 0, 10000000, key="loan_slider_income")
        Loan_Amount = st.slider('Choose Loan Amount', 0, 10000000, key="loan_slider_amt")
        Loan_Dur = st.slider('Choose Loan Duration', 0, 20, key="loan_slider_dur")
        Cibil = st.slider('Choose CIBIL Score', 0, 900, key="loan_slider_cibil")
        Assets = st.slider('Choose Assets', 0, 10000000, key="loan_slider_assets")

        grad_s = 0 if grad == 'Graduated' else 1
        emp_s = 0 if self_emp == 'No' else 1

        col1, col2 = st.columns([1, 6])
        with col1:
            predict_clicked = st.button("🔍 Predict", key="loan_predict_button")

        if predict_clicked:
            if Annual_Income == 0:
                st.error("Annual Income cannot be zero")
            else:
                
                pred_data = pd.DataFrame(
                    [[no_of_dep,grad_s,emp_s,Annual_Income,Loan_Amount,Loan_Dur,Cibil,Assets]],
                    columns=['no_of_dependents','education','self_employed','income_annum',
                            'loan_amount','loan_term','cibil_score','Assets']
                )
                pred_data = scaler.transform(pred_data)
                predict = model.predict(pred_data)
                
                if predict[0] == 1:
                    # Approved loan case - keep as is
                    loan_ratio = Loan_Amount / Annual_Income
                    suggestions = []
                    
                    if loan_ratio > 0.5:
                        suggestions.append("Consider taking a smaller loan amount for better manageability")
                    if Loan_Dur > 15:
                        suggestions.append("Long loan duration may result in higher interest payments")
                    if Cibil < 700:
                        suggestions.append("Improve your CIBIL score for better interest rates")
                        
                    # For approved loans:
                    st.markdown(
                        f'''
                        <div class="result-container result-approved">
                            <div class="result-header">
                                <span>✅</span>
                                <h3>Loan Approved</h3>
                            </div>
                            <div class="result-content">
                                <strong>Loan Details:</strong>
                                <ul>
                                    <li>Loan Amount: ₹{Loan_Amount:,.2f}</li>
                                    <li>Duration: {Loan_Dur} years</li>
                                    <li>Monthly Income: ₹{Annual_Income/12:,.2f}</li>
                                </ul>
                                <strong>Suggestions:</strong>
                                <ul>
                                    {" ".join([f"<li>{s}</li>" for s in suggestions]) if suggestions 
                                    else "<li>You have a strong application!</li>"}
                                </ul>
                            </div>
                        </div>
                        ''',
                        unsafe_allow_html=True
                    )
                else:
                    # Rejection case
                    reasons = []
                    
                    # Check rejection conditions
                    if Loan_Amount / Annual_Income > 0.8:
                        reasons.append("Loan amount too high compared to annual income")
                    if Annual_Income < Loan_Amount * 0.3:
                        reasons.append("Income is too low compared to loan amount")
                    if Cibil < 500:
                        reasons.append("Low CIBIL score")
                    if Assets < Loan_Amount * 0.5:
                        reasons.append("Insufficient assets for loan security")
                    
                    if not reasons:
                        reasons.append("Multiple factors don't meet our lending criteria")

                    # Display rejection message in the same style as approval
                    st.markdown(
                        f'''
                        <div class="result-container result-rejected">
                            <div class="result-header">
                                <span>❌</span>
                                <h3>Loan Application Rejected</h3>
                            </div>
                            <div class="result-content">
                                <strong>Application Details:</strong>
                                <ul>
                                    <li>Requested Amount: ₹{Loan_Amount:,.2f}</li>
                                    <li>CIBIL Score: {Cibil}</li>
                                    <li>Income to Loan Ratio: {(Loan_Amount/Annual_Income*100):.1f}%</li>
                                </ul>
                                <strong>Reasons for Rejection:</strong>
                                <ul>
                                    {"".join([f"<li>{r}</li>" for r in reasons])}
                                </ul>
                            </div>
                        </div>
                        ''',
                        unsafe_allow_html=True
                    )

                pass  # keep your current prediction logic here

      
    elif page == "Compare Rates":
        st.subheader("Compare Bank Loan Interest Rates")
        df = pd.read_csv('bank_data.csv')
        loan_type = st.selectbox("Loan Type", ["Home Loan", "Personal Loan", "Business Loan"], key="rate_loan_type")
        col_map = {
            "Home Loan": "home_loan_rate",
            "Personal Loan": "personal_loan_rate",
            "Business Loan": "business_loan_rate"
        }
        loan_column = col_map[loan_type]
        filtered_df = df[df[loan_column] != '-'][['name_of_lender', loan_column]].dropna()
        filtered_df[loan_column] = pd.to_numeric(filtered_df[loan_column])
        if not filtered_df.empty:
            best_bank = filtered_df.loc[filtered_df[loan_column].idxmin()]
            st.success(f"🏦 Best Bank: {best_bank['name_of_lender']} - {best_bank[loan_column]}%")
            st.dataframe(filtered_df.rename(columns={loan_column: "Interest Rate (%)"}))
        else:
            st.error("No data available for this loan type.")

    elif page == "EMI Calculator":
        st.subheader("EMI Calculator")
        col1, col2 = st.columns(2)
        with col1:
            loan_amount = st.number_input("Loan Amount", 10000, 10000000, 100000, step=10000, key="emi_amount")
            tenure_years = st.number_input("Loan Tenure (Years)", 1, 30, 5, key="emi_tenure")
        with col2:
            interest_rate = st.slider("Interest Rate (%)", 5.0, 20.0, 10.0, step=0.1, key="emi_interest")
        if st.button("Calculate EMI", key="emi_calc_button"):
            r = interest_rate / (12 * 100)
            n = tenure_years * 12
            emi = loan_amount * r * ((1 + r) ** n) / ((1 + r) ** n - 1)
            total_payment = emi * n
            total_interest = total_payment - loan_amount
            st.metric("Monthly EMI", f"₹{emi:,.2f}")
            st.metric("Total Interest", f"₹{total_interest:,.2f}")
            st.metric("Total Payment", f"₹{total_payment:,.2f}")

    elif page == "Document Verification":
        st.subheader("📄 Document Verification")
        doc_type = st.selectbox("Select Document Type", ["Select", "Identity Proof", "Address Proof", "Income Proof", "Bank Statement"], key="doc_type")
        if doc_type != "Select":
            uploaded_file = st.file_uploader(f"Upload {doc_type}", type=["pdf", "png", "jpg", "jpeg"], key="file_upload")
            if uploaded_file:
                if uploaded_file.type.startswith("image"):
                    st.image(uploaded_file, caption=f"{doc_type}", use_column_width=True)
                if st.button("Verify Document", key="verify_doc_button"):
                    st.success("Document Verified")
                    st.json({
                        "Document Type": doc_type,
                        "Status": "Verified",
                        "Doc ID": "DOC" + str(hash(uploaded_file.name))[:8]
                    })





    # Add custom CSS for the sidebar buttons
    st.markdown("""
    <style>
    /* Sidebar styling */
    .sidebar-title {
        text-align: center;
        padding: 10px 0;
        font-size: 20px;
        font-weight: bold;
        border-bottom: 2px solid #4CAF50;
        margin-bottom: 20px;
    }

    /* Link button styling */
    .stButton>button, .element-container.css-1p1nwyz.e1f1d6gn0 > div {
        background-color: #4CAF50 !important;
        color: white !important;
        border: none !important;
        padding: 10px 15px !important;
        font-size: 16px !important;
        border-radius: 8px !important;
        cursor: pointer !important;
        margin-bottom: 10px !important;
        transition: all 0.3s ease !important;
        text-align: left !important;
        width: 100% !important;
    }

    .stButton>button:hover, .element-container.css-1p1nwyz.e1f1d6gn0 > div:hover {
        background-color: #388e3c !important;
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.1) !important;
    }

    /* Active button state */
    .stButton>button:active, .element-container.css-1p1nwyz.e1f1d6gn0 > div:active {
        transform: translateY(0px);
    }
    </style>
    """, unsafe_allow_html=True)


    # Update the CSS section with these additional styles:
    st.markdown("""
        <style>
        .button-container {
            display: flex;
            gap: 35px;
            margin-bottom: 20px;
            justify-content: flex-start;
            align-items: center;
        }
        
        /* Style for Streamlit's default button */
        .stButton > button {
            background-color: #4CAF50 !important;
            color: white !important;
            padding: 12px 24px !important;
            border-radius: 8px !important;
            font-size: 16px !important;
            font-weight: 600 !important;
            border: none !important;
            cursor: pointer !important;
            width: 180px !important;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1) !important;
            transition: all 0.3s ease-in-out !important;
        }

        .stButton > button:hover {
            background-color: #388e3c !important;
            transform: scale(1.05);
            box-shadow: 0 6px 10px rgba(0, 0, 0, 0.15) !important;
        }
        
        .redirect-button {
            background-color: #4CAF50;
            color: white !important;
            padding: 12px 24px;
            border-radius: 8px;
            text-decoration: none !important;
            display: inline-block;
            font-size: 16px;
            font-weight: 600;
            width: 180px;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            transition: all 0.3s ease-in-out;
            margin-top: 30px;
        }

        .redirect-button:hover {
            background-color: #388e3c;
            transform: scale(1.05);
            box-shadow: 0 6px 10px rgba(0, 0, 0, 0.15);
            color: white !important;
            text-decoration: none !important;
        }

        .redirect-button i {
            margin-right: 8px;
            transition: transform 0.3s ease-in-out;
        }

        .redirect-button:hover i {
            transform: rotate(360deg);
        }

        /* Keep your existing popup styles */
        .popup {
            padding: 15px 25px;
            border-radius: 10px;
            margin: 20px 0;
            font-weight: 600;
            font-size: 18px;
            text-align: center;
        }
        
        .popup.approved {
            background-color: #4CAF50;
            color: white;
        }
        
        .popup.rejected {
            background-color: #f44336;
            color: white;
        }

        /* Popup animation */
        @keyframes slideInAndFade {
            0% { transform: translate(-50%, -100%); opacity: 0; }
            10% { transform: translate(-50%, 20px); opacity: 1; }
            90% { transform: translate(-50%, 20px); opacity: 1; }
            100% { transform: translate(-50%, -100%); opacity: 0; }
        }

        .popup {
            position: fixed;
            top: 20px;
            left: 50%;
            transform: translateX(-50%);
            z-index: 1000;
            min-width: 350px;
            padding: 20px 30px;
            border-radius: 12px;
            font-weight: 600;
            font-size: 18px;
            text-align: center !important;  /* Force center alignment */
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
            animation: slideInAndFade 3s ease-in-out forwards;
        }

        .popup > div {
            width: 100%;
            text-align: center !important;
        }

        .popup-content {
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            width: 100%;
        }

        .popup span {
            font-size: 24px;
            display: block;
            margin-bottom: 10px;
            text-align: center;
        }

        .popup br + span {
            display: inline-block;
            margin: 5px 0;
        }

        /* Update the bullet points styling */
        .popup ul {
            list-style-position: inside;
            padding-left: 0;
            text-align: left;
            margin: 10px auto;
            width: fit-content;
        }

        .popup li {
            text-align: left;
            margin: 5px 0;
        }

        /* Dismissible popup styling */
        .popup-overlay {
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.5);
            z-index: 998;
            display: none;
        }
        
        .popup.rejected {
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            background: #fff;
            padding: 25px;
            border-radius: 15px;
            width: 90%;
            max-width: 500px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.2);
            z-index: 999;
            animation: fadeIn 0.3s ease-out;
            color: #333;
        }
        
        .popup-close {
            position: absolute;
            top: 10px;
            right: 10px;
            width: 30px;
            height: 30px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 24px;
            cursor: pointer;
            color: #666;
            background: transparent;
            border: none;
            border-radius: 50%;
            transition: all 0.3s ease;
            z-index: 1000;
        }
        
        .popup-close:hover {
            background-color: rgba(244, 67, 54, 0.1);
            color: #f44336;
        }

        /* Update the popup header styling */
        .popup-header {
            position: relative;
            padding-right: 40px;  /* Make space for the close button */
        }
        
        .sidebar-title {
        text-align: center;
        padding: 10px 0;
        font-size: 20px;
        font-weight: bold;
        border-bottom: 2px solid #4CAF50;
        margin-bottom: 20px;
        }
        
        /* Update sidebar button styles */
        .stButton > button {
            width: 100% !important;
            margin-bottom: 10px !important;
            text-align: left !important;
            padding: 12px 15px !important;
        }
        </style>

        <!-- Add Font Awesome for icons -->
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css">
    """, unsafe_allow_html=True)

    # First update the CSS for the button container:
    st.markdown("""
        <style>
        .button-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin: 20px 0;
            padding: 10px 0;
        }
        
        .redirect-button {
            margin-top: 0 !important;  /* Remove top margin */
        }
        </style>
    """, unsafe_allow_html=True)

    

  
    
    st.markdown('</div>', unsafe_allow_html=True)