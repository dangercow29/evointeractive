import streamlit as st
import numpy as np
import pandas as pd
import random

# --- CONFIGURATION ---
st.set_page_config(page_title="Evolution Simulator", layout="wide")
st.title("🧬 Animal Evolution Simulator")

# --- SIDEBAR CONTROLS ---
st.sidebar.header("Initial Settings")
start_pop = st.sidebar.slider("Starting Population Size", 10, 500, 100)
genetic_diversity = st.sidebar.slider("Starting Genetic Diversity", 0.1, 1.0, 0.5)

st.sidebar.header("Selection Pressures")
pressures = st.sidebar.multiselect(
    "Select Selection Pressures",
    ["Predators", "Limited Food", "Habitat: Tundra", "Habitat: Forest", "Habitat: Desert"]
)

# --- INITIALIZATION ---
if 'history' not in st.session_state:
    st.session_state.day = 0
    # Traits: [Fur (0-1: light-dark), Size (0-1), Eyes (0-1), Limbs (0-1), Ears (0-1)]
    # Diversity adjusts the spread of the random normal distribution
    pop = np.random.normal(0.5, 0.5 * genetic_diversity, (start_pop, 5))
    st.session_state.population = np.clip(pop, 0, 1)
    st.session_state.history = []

def run_day():
    pop = st.session_state.population
    if len(pop) == 0:
        return
    
    # Calculate Fitness
    fitness = np.ones(len(pop))
    
    for p in pressures:
        if p == "Predators":
            # Survival based on speed (limbs), detection (ears), and camo (fur color)
            fitness *= (pop[:, 3] + pop[:, 4]) / 2  # Speed + Ears
        if p == "Limited Food":
            # Small size survives better when food is low
            fitness *= (1 - pop[:, 1]) 
        if "Habitat" in p:
            target_color = 0.1 if "Tundra" in p else 0.8 if "Forest" in p else 0.4
            # Camouflage fitness: closer to habitat color = better
            fitness *= (1 - np.abs(pop[:, 0] - target_color))

    # Survival: Probability of surviving the day
    survival_prob = np.clip(fitness, 0.1, 0.9)
    survivors = pop[np.random.rand(len(pop)) < survival_prob]
    
    # Reproduction (only if there are survivors)
    if len(survivors) > 1:
        offspring_count = min(len(survivors) * 2, 500) # Cap at 500
        parents_idx = np.random.choice(len(survivors), offspring_count)
        offspring = survivors[parents_idx]
        # Mutation
        mutation = np.random.normal(0, 0.05, offspring.shape)
        offspring = np.clip(offspring + mutation, 0, 1)
        st.session_state.population = offspring
    else:
        st.session_state.population = np.array([])

    st.session_state.day += 1
    avg_traits = np.mean(st.session_state.population, axis=0) if len(st.session_state.population) > 0 else [0]*5
    st.session_state.history.append([st.session_state.day, len(st.session_state.population)] + list(avg_traits))

# --- UI INTERACTION ---
col1, col2 = st.columns([1, 3])

with col1:
    if st.button("Run Next 10 Days"):
        for _ in range(10):
            run_day()
    if st.button("Reset Simulation"):
        st.session_state.clear()
        st.rerun()

    st.metric("Current Day", st.session_state.day)
    st.metric("Population Size", len(st.session_state.population))

with col2:
    if st.session_state.history:
        df = pd.DataFrame(st.session_state.history, columns=["Day", "Pop", "Fur Color", "Size", "Eyes", "Limbs", "Ears"])
        st.subheader("Trait Evolution Over Time")
        st.line_chart(df.set_index("Day")[["Fur Color", "Size", "Eyes", "Limbs", "Ears"]])
        
        st.subheader("Population Dynamics")
        st.line_chart(df.set_index("Day")["Pop"])
    else:
        st.info("Click 'Run' to start the evolution process.")

# --- VISUALIZATION OF THE "AVERAGE" ANIMAL ---
if len(st.session_state.population) > 0:
    avg = np.mean(st.session_state.population, axis=0)
    st.write("### Current Average Animal")
    st.write(f"**Fur Tone:** {'Light' if avg[0] < 0.4 else 'Medium' if avg[0] < 0.7 else 'Dark'}")
    st.write(f"**Size:** {avg[1]*10:.1f} meters")
    st.write(f"**Leg Strength/Count:** {avg[3]*100:.0f}% optimized for speed")
    st.write(f"**Ear Sensitivity:** {avg[4]*100:.0f}%")