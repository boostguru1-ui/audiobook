import os       
import requests

def run_test():
      response = requests.get("http://localhost:5000")
      if response.status_code == 200:
          print("Test erfolgreich!")
      else:
          print(f"Test fehlgeschlagen. Statuscode: {response.status_code}")

      if __name__ == "__main__":
      run_test()