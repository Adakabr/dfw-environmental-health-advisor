# Project Idea Notes — DFW Environmental Health Risk Advisor

## Overview

This project builds a command-line Python tool that gives Dallas-Fort Worth residents
personalized outdoor health risk guidance based on real-time environmental data.

## Core Concept

The user provides three inputs:
1. Their location within the DFW metro area
2. A brief health profile (e.g., age group, any relevant conditions such as asthma or heart disease)
3. Their planned outdoor activity (e.g., running, yard work, walking)

From those inputs the program does everything else automatically.

## What the Program Does

**Data retrieval (automated)**
- Fetches current air quality data (AQI and pollutant breakdown) from an API such as AirNow or PurpleAir
- Fetches current weather data (temperature, relative humidity, wind speed, sky conditions) from an API such as Open-Meteo or the National Weather Service

**Calculations**
- Computes the heat index using the National Weather Service Rothfusz regression equation applied to the retrieved temperature and relative humidity values
- Derives AQI category from the raw AQI value using EPA breakpoints

**Risk Classification**
- Assigns an air quality risk level (Good / Moderate / Unhealthy for Sensitive Groups / Unhealthy / Very Unhealthy / Hazardous)
- Assigns a heat risk level (Low / Caution / Extreme Caution / Danger / Extreme Danger)
- Applies a compound exposure rule that elevates overall risk when both air quality and heat risk are simultaneously elevated

**Output**
- Displays a human-readable, personalized recommendation in the terminal
- Saves a structured plain-text or Markdown report to the outputs/ folder
- Exports a CSV log of the session data to the outputs/ folder
- Later phases will add geographic visualizations saved to maps/ and statistical charts saved to charts/

## Why DFW

The Dallas-Fort Worth metro area experiences some of the most intense heat events in the continental
United States, combined with ozone and particulate pollution driven by traffic, industry, and
regional geography. The combination of extreme heat and poor air quality creates compound health
risks that are not fully captured by looking at either factor alone. This project attempts to
surface that compound risk in a simple, accessible tool.

## Intended Users

Residents of DFW who want practical, location-specific guidance before deciding whether and how to
spend time outdoors — especially older adults, children, and people with respiratory or
cardiovascular conditions.
