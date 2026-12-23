// The tour's clock and shot order, with no page or renderer in it. A shot
// starts at tick 0, on the first frame drawn once its map is ready.
const LONGEST_STEP=.25;

export function createPlayer({ticksPerSecond,scenes}){
 const player={
  index:0,tick:0,playing:false,ready:false,ended:false,
  get scene(){return scenes[player.index]},
  /** Go to the start of a shot. The clock waits until the caller sets `ready`. */
  open(index){
   player.index=Math.max(0,Math.min(scenes.length-1,index));
   player.tick=0;player.ready=player.ended=false;
  },
  back(){player.open(player.ended?player.index:player.index-1)},
  skip(){if(player.index<scenes.length-1)player.open(player.index+1);else player.end()},
  end(){player.tick=player.scene.ticks;player.playing=false;player.ended=true},
  /** Advance by elapsed time. A long stall slows the tour and skips nothing. */
  step(seconds){
   if(!player.playing||!player.ready)return;
   // Sums of frame times drift in the last digits. Rounding keeps a cut on its tick at any frame rate.
   player.tick=Math.round((player.tick+Math.max(0,Math.min(LONGEST_STEP,seconds))*ticksPerSecond)*1e6)/1e6;
   if(player.tick>=player.scene.ticks)player.skip();
  }
 };
 return player;
}
