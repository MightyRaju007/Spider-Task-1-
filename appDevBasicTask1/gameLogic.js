let userInput;
let botChoice;
let spiderNumber;

function getInput()
{
	document.getElementById("submit").addEventListener( "click", () => {
		userInput = document.getElementById("user_input").value
		if (userInput == "")
		{
			return "empty input"
		}
		botChoice = Math.floor(Math.random() * 101)
		userInput = Number(userInput)
		if ((userInput > 100) || (userInput < 0))
		{
			return "invalid input"
		}
		else
		{
			gameLogic()
		}
	});
}

function gameLogic()
{
	document.getElementById("userChoice").textContent = userInput
        document.getElementById("botChoice").textContent = botChoice
        spiderNumber = Math.round(((userInput + botChoice)/2) * 0.8)
	document.getElementById("spiderNumber").textContent = spiderNumber
        if ( Math.abs(userInput - spiderNumber) > Math.abs(botChoice - spiderNumber) )
        {
        	document.getElementById("winner").textContent = "BOT"
        }
        else if ( Math.abs(userInput - spiderNumber) < Math.abs(botChoice - spiderNumber) )
        {
        	document.getElementById("winner").textContent = "YOU"
        }
        else
        {
        	document.getElementById("winner").textContent = "TIE"
        }
	document.getElementById("container").style.display = "none"
	document.getElementById("result").style.display = "block"

}
