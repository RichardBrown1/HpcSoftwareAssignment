# README.MD 
## For Developers  
### Git
Master branch is protected.    
Please Squash commit Pull Requests.     
Also don't review PRs just merge them into master when done immediately, we can fix stuff up later.    

### Running
```
python3 -m pip install reframe
source ~/reframe-venv/bin/activate
reframe -C config.py -c main.py -r
```


### Development for Module / Test
`source env.sh` will use the existing modules so you can debug and run the program locally.   

Using VSCode it supports #region and #endregion
(Optional) Using vim editor marker to collapse regions marked by {{{ }}}
Makes it easy to read if you edit on HPC instead of on your own IDE
`set foldmethod=marker` - can add to .vimrc


