document.addEventListener("DOMContentLoaded", function () {

    document.querySelectorAll(".card-list").forEach(function (list) {

        new Sortable(list, {

            group: "trello",

            animation: 150,

            ghostClass: "sortable-ghost",

            chosenClass: "sortable-chosen",

            onEnd: function (evt) {

                const cards = [];

                evt.to.querySelectorAll(".sortable-card").forEach(function(card, index){

                    cards.push({

                        card_id: card.dataset.cardId,

                        position: index

                    });

                });

                fetch("/cards/reorder",{

                    method:"POST",

                    headers:{
                        "Content-Type":"application/json"
                    },

                    body:JSON.stringify({

                        list_id:evt.to.dataset.listId,

                        cards:cards

                    })

                });

                if(evt.from!==evt.to){

                    const oldCards=[];

                    evt.from.querySelectorAll(".sortable-card").forEach(function(card,index){

                        oldCards.push({

                            card_id:card.dataset.cardId,

                            position:index

                        });

                    });

                    fetch("/cards/reorder",{

                        method:"POST",

                        headers:{
                            "Content-Type":"application/json"
                        },

                        body:JSON.stringify({

                            list_id:evt.from.dataset.listId,

                            cards:oldCards

                        })

                    });

                }

            }

        });

    });

});