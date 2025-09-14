
## Assignment Understanding
Assuming the CSV file is the database and not an actual input to each API call.

An empty file returns an error. (A choice)


## Error Handling

Assuming properly formatted CSV file, that path exists, correct keys exist.
Otherwise implement proper error handling for these cases. For this assignment I feel this acknowledgment is sufficient to not bloat the code.




## Output Format
As the example shows rounded numbers to two decimals for the percentage and integers for the stock values I've kept it this way.


## Speed Up and Caching

Did implement some lazy loading of the winners. Since the database is a CSV file that I assume would only add new values and is sorted by timestamp. We could also just keep track of the latest entry and the previous day's latest value for all stocks and today's latest value. Then just read from that point forward. 


## Formatting and Linting
Could do some mypy and black for formatting and linting but might get too much for this project size.


## Testing

The testing is of the business logic and the caching. Could potentially increase both error handling and add integration tests.
We could test large files, file access race conditions, stress testing but all those feel too much for this project.


## Deployment

This is just deployed as a local service on my computer. Could be deployed on railway, vercel, GCP.
