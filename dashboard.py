import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go


@st.cache_data
def load_data():

    main_data_df = pd.read_csv("./main_data.csv")
    main_data_df['delivery_lag'] = main_data_df['delivery_time'] - main_data_df['estimated_delivery_time']
    main_data_df['delivery_status'] = np.where(main_data_df['delivery_lag'] <= 0, 'Tepat Waktu', 'Terlambat')

    month_order = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'July', 'Aug' , "Sept", "Oct", "Nov", "Des"]
    main_data_df['delivery_month'] = pd.Categorical(main_data_df['delivery_month'], categories=month_order, ordered=True)
    main_data_df['approval_month'] = pd.Categorical(main_data_df['approval_month'], categories=month_order, ordered=True)

    return main_data_df


main_data_df = load_data() 

st.set_page_config(
    page_title="Dashboard Pengiriman dan Pemenuhan",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Dashboard Kinerja Pengiriman & Pemenuhan")
st.markdown("Analisis metrik kunci seperti waktu pengiriman, ketepatan waktu, dan efisiensi pemenuhan.")


st.sidebar.header("Filter Analisis")


selected_delivery_months = st.sidebar.multiselect(
    "Pilih Bulan Pengiriman",
    options=main_data_df['delivery_month'].unique().tolist(),
    default=main_data_df['delivery_month'].unique().tolist()
)


selected_on_time_status = st.sidebar.multiselect(
    "Status Ketepatan Waktu",
    options=['Tepat Waktu', 'Terlambat'],
    default=['Tepat Waktu', 'Terlambat']
)


main_data_df_filtered = main_data_df[main_data_df['delivery_month'].isin(selected_delivery_months)]
main_data_df_filtered = main_data_df_filtered[main_data_df_filtered['delivery_status'].isin(selected_on_time_status)]


col1, col2, col3 = st.columns(3)


avg_delivery_time = main_data_df_filtered['delivery_time'].mean()
col1.metric(
    label="Waktu Pengiriman Rata-Rata",
    value=f"{avg_delivery_time:,.2f} Hari",
    delta=f"Est. {main_data_df_filtered['estimated_delivery_time'].mean():,.2f} Hari"
)


on_time_rate = main_data_df_filtered['is_on_time'].mean() * 100
col2.metric(
    label="Tingkat Ketepatan Waktu",
    value=f"{on_time_rate:,.1f}%",
    delta_color="off"
)


avg_fulfillment_hours = main_data_df_filtered['fulfillment_time_hours'].mean()
col3.metric(
    label="Waktu Pemenuhan Rata-Rata",
    value=f"{avg_fulfillment_hours:,.0f} Jam",
    delta=f"{avg_fulfillment_hours / 24:,.1f} Hari"
)

st.markdown("---") 


col4 , col5 = st.columns(2)


with col4:
    st.subheader("Distribusi Waktu Pengiriman")
    fig_hist = go.Figure()
    fig_hist.add_trace(go.Histogram(
        x=main_data_df_filtered['delivery_time'],
        name='Aktual',
        opacity=0.7,
        marker_color='#1f77b4'
    ))
    fig_hist.add_trace(go.Histogram(
        x=main_data_df_filtered['estimated_delivery_time'],
        name='Estimasi',
        opacity=0.7,
        marker_color='#ff7f0e'
    ))
    fig_hist.update_layout(barmode='overlay', xaxis_title="Waktu (Hari)", yaxis_title="Jumlah Pesanan", legend_title="Metrik")
    st.plotly_chart(fig_hist, use_container_width=True)


st.markdown("---")
st.subheader("Analisis Waktu Pemenuhan dan Keterlambatan")
col6, col7 = st.columns(2)


with col6:
    st.subheader("Box Plot Perbedaan Waktu Pengiriman (Lag)")
    fig_box = px.box(
        main_data_df_filtered,
        y='delivery_lag',
        x='delivery_status',
        title='Perbedaan Waktu (Hari) per Status',
        labels={'delivery_lag': 'Perbedaan Waktu (Hari)', 'delivery_status': 'Status Pengiriman'},
        color='delivery_status',
        color_discrete_map={'Tepat Waktu': 'green', 'Terlambat': 'red'}
    )
    fig_box.update_layout(yaxis_title="Aktual - Estimasi (Hari)")
    st.plotly_chart(fig_box, use_container_width=True)


if st.checkbox('Tampilkan Data Mentah'):
    st.subheader('Data Mentah (Filtered)')
    st.write(main_data_df_filtered)