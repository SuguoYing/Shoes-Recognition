

An Image classification Model from Data collection, cleaning, model training as well as deployment and API integration<br/>
The final app can classify 36 different types of shoes for both males and females.<br/>


## Types of Shoes and Their Categories are:

### Athletic Shoes:
   1. Basketball shoes
   2. Ballet flats
   3. Climbing shoes
   4. Golf shoes 
   5. High-tops shoes 
   6. Ice-skates shoes
   7. Running shoes
   8. Soccer shoes

### Boots:
   1. Army boots
   2. Chelsea Boot
   3. Cowboy boots
   4. Hiking boots
   5. Knee high boots
   6. Uggs
   7. Wellington boots 

### Cassual Shoes:
   1. Chuck Taylor
   2. Flip flop
   3. Old skool
   4. Sandal
   5. Sneakers
   6. Moccasin
   7. Mule shoes


### Dress Shoes:
   1. Brogues
   2. Derby shoe
   3. Dress shoe
   4. Loafer
   5. Oxford shoe

### Women's Heels:
   1. Cone heels
   2. Court shoes
   3. High heels
   4. Kitten heels
   5. Laced booties
   6. Lita shoe
   7. Mary Jane platforms
   8. Platform heels
   9. Wedges shoe


# Training and Data Cleaning
**Training:** Fine-tuned a resnet34 model for 5 epochs initially and then with 2 epochs 4 times and got up to 89.6% accuracy. <br/>
**Data Cleaning:** This part took the highest time. Since the collected data were from the browser, there were many noises. Also, there were images that contained Animations, adds as well as there were garbage data that contains irrelevant subjects. The was cleaned and updated by using fastai library `ImageClassifierCleaner`.the data were cleaned each time after training and finetuning till the last time which was the final iteration of the model. <br/>
