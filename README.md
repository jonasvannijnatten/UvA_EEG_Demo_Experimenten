# Installation
## 1.1 Install uv (if not yet installed)
install uv through the terminal  
Windows powershell:  
`powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"`

MacOS & Linux terminal:  
`curl -LsSf https://astral.sh/uv/install.sh | sh`


## 1.2 Download .zip file from Github  
* Download the project as .zip file  
* Unzip the file in a handy place  
 
<kbd><img src="README_files/images/download_zip.png" width=800/></kbd>  

## 1.3 Open VS Code in the correct folder
* Open VS Code  
* Click File > Open Folder  
* Select the folder where you just unzipped the project  

<kbd><img src="README_files/images/VS_Code_open_folder.gif" width=800/></kbd>  

## 1.4 Sync environment as intended by instructor
Open a terminal in VS code and run:  
`uv sync`  
   
<kbd><img src="README_files/images/VS_Code_uv_sync.gif" width=800/></kbd>  

# 2. Run your app/test/script
Run the demo's by typing the following command in the terminal:  
`uv run name_of_script.py`  
For this EEG demo there are three scripts.   
1. Demo_Artefacten.py  
2. Demo_OgenOpenDicht.py  
3. Demo_Flanker.py  

After the Flanker task finishes, it reports correct-trial reaction-time
statistics and error counts for congruent and incongruent trials, and displays
these comparisons in a figure. Missed responses are included in the error
count and are also reported separately.