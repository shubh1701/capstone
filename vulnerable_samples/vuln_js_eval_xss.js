// sample vulnerable JS
const userInput = req.query.input;
eval(userInput); // dangerous
