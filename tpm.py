import sys
import os
import subprocess

# 필요한 패키지 자동 설치
required_packages = ['streamlit', 'numpy', 'pandas', 'joblib', 'scikit-learn']
for package in required_packages:
    try:
        __import__(package if package != 'scikit-learn' else 'sklearn')
    except ImportError:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])

# streamlit run으로 자동 재실행
if os.environ.get('STREAMLIT_RUNNING') != '1':
    os.environ['STREAMLIT_RUNNING'] = '1'
    from streamlit.web import cli as stcli
    sys.argv = ["streamlit", "run", os.path.abspath(__file__)]
    sys.exit(stcli.main())

# ===== Streamlit 앱 코드 =====
import streamlit as st
import pandas as pd
import joblib

st.title("방울토마토 착과율 예측 머신러닝 모델")
st.write("재배 환경 정보를 입력하면 방울토마토의 착과율을 예측합니다.")

model = joblib.load("tpm.pkl")

st.sidebar.header("머신러닝 모델 설계 실습 (랜덤포레스트)")

temp = st.slider("내부온도 (℃)", 10.0, 40.0, 24.0)
humidity = st.slider("내부습도 (%)", 30.0, 100.0, 80.0)
soil_temp = st.slider("지온 (℃)", 10.0, 35.0, 25.0)

# 학습 시 사용한 컬럼명과 동일하게 DataFrame 생성
input_data = pd.DataFrame([[temp, humidity, soil_temp]], columns=['내부온도', '내부습도', '지온'])

if st.button("착과율 예측하기"):
    prediction = model.predict(input_data)
    st.success(f"예측 착과율 : {prediction[0]:.1f}%")