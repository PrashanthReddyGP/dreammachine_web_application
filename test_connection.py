# test_connection.py
import asyncio
from binance.async_client import AsyncClient
from binance.exceptions import BinanceAPIException

# --- IMPORTANT: Paste your API keys here for this one-time test ---
API_KEY = "vHXKwY8DFru6MeYjRhc4Q5REIrOTqepIVvOIbk3ZoN9G7GVByN7FCVPXT7CDAyfN"
SECRET_KEY = "GyvLvJa6blVV2hHSjj2mHJUzPSzx2hnEwfBk8pVWdPnFYuQi3wYexGbiLWpgcdMY"

async def main():
    """Makes a single, safe API call to check the connection status."""
    print("Attempting a safe connection test...")
    client = None
    try:
        # Initialize the client
        client = await AsyncClient.create(API_KEY, SECRET_KEY)

        # Make a single, lightweight, authenticated API call
        account_info = await client.get_account()

        # If the call above succeeds, the ban is lifted.
        print("\n✅ SUCCESS! The IP ban is lifted. You are clear to run the application.")

    except BinanceAPIException as e:
        # Check if the error is specifically the rate-limit ban
        if e.code == -1003:
            print(f"\n❌ FAILED. The IP ban is still active. Error: {e.message}")
        else:
            # Handle other potential API errors (e.g., invalid keys)
            print(f"\n❌ FAILED. An API error occurred: Code={e.code}, Message={e.message}")
            print("   Please check if your API keys are correct and have the right permissions.")

    except Exception as e:
        # Handle other errors like network issues
        print(f"\n❌ FAILED. An unexpected error occurred: {e}")

    finally:
        # Always ensure the client connection is closed
        if client:
            await client.close_connection()
        print("\nTest complete.")

if __name__ == "__main__":
    asyncio.run(main())