#!/usr/bin/env python3
"""
Launcher script for Bharat-Localize Platform (SIH25203)
Ministry of Skill Development & Entrepreneurship (MSDE)
"""
import uvicorn
import os
import sys

def main():
    print("=" * 70)
    print("STARTING BHARAT-LOCALIZE PLATFORM (SIH25203)")
    print("=" * 70)
    print("• Backend API:      http://localhost:8000/docs")
    print("• Web Application:  http://localhost:8000")
    print("• Target Languages: Hindi (hi), Punjabi (pa), Marathi (mr), Bengali (bn), Tamil (ta), Telugu (te)")
    print("• Vocational Trades: Electrician, Automotive, Fitting, Healthcare")
    print("=" * 70)

    uvicorn.run(
        "localization_engine.web.app:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )

if __name__ == "__main__":
    main()
