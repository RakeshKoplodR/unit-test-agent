from src.graph.state import AgentState


class ValidationRouter:

    def validation_router(self, state:AgentState):


        #for result in validation_results:
#         print(f"{result.test_file}")
#         print(f"\n Success: {result.success}")
#         if not result.success:
#             failed_result = result
#             print(result.failure_log)
#             break

#     if not failed_result:
#         print("All generated tests passed.")
#         return

        validation_results = state['validation_result']


        if validation_results is not None:
            for validation in validation_results:

                if validation.success:
                    return "end"

                if state['repair_attempts'] >= 3:
                    return "end"

                return "repair"

        # validation_result = state["validation_result"]

        # if validation_result is not None:
        #     if validation_result.success:
        #         return "end"
        
        #     if state['repair_attempts'] >= 3:
        #         return "repair"
        # # Rakesh: Remove else condition
        # else:
        #     return "end"
        
        # return "repair"

        