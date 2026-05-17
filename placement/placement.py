import sys
import math
# THIS CODE MAPS USER INPUT TO SMALLER NUMBERS TO INCREASE EFFICIENCY.


class Minimizer:
     
    biggest_divisor = sys.maxsize
    
    

    def get_biggest_divisor(original_number): 
          
          legal_rounding_error = 0.01 # is interpreted proportionally
          current_divisor = 2

          while current_divisor < original_number: 
               
            if current_divisor > Minimizer.biggest_divisor: 
                    break
            

            approximate_number = math.ceil(original_number/current_divisor)
            approximate_number *= current_divisor

            rounding_error = ( approximate_number/original_number ) - 1
            #print(f"Number: {original_number}, Divisor: {current_divisor}, error: {rounding_error}")


            if rounding_error > legal_rounding_error: 

                print("ERGEBNIS: ", current_divisor-1)
                Minimizer.biggest_divisor = min( Minimizer.biggest_divisor, current_divisor-1 ) 
                break

            current_divisor += 1

